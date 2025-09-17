"""
Flask API service for trading operations with authentication
"""
import os
import json
import hashlib
import base64
import hmac
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Flask, request, jsonify, g
from typing import Dict, Optional, Any

import libs.xt_adapter
from libs import utils
from libs.trader import Trader
from libs.models import AccountAsset, Order, Trade
from libs.errors import NotConnectError
from xtquant import xtconstant
import libs.logger as logger

app_logger = logger.get_app_logger()
trade_logger = logger.get_trade_logger()

app = Flask(__name__)

# Configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-in-production')
TOKEN_EXPIRE_HOURS = 24

# In-memory user storage (in production, use a database)
USERS = {
    "admin": {
        "password": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": "admin"
    },
    "trader": {
        "password": hashlib.sha256("trader123".encode()).hexdigest(),
        "role": "trader"
    }
}

def base64url_encode(data: bytes) -> str:
    """Base64 URL-safe encoding"""
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('utf-8')

def base64url_decode(data: str) -> bytes:
    """Base64 URL-safe decoding"""
    padding = len(data) % 4
    if padding > 0:
        data += '=' * (4 - padding)
    return base64.urlsafe_b64decode(data)

def generate_token(username: str) -> str:
    """Generate JWT token for authenticated user"""
    now = datetime.now(timezone.utc)
    payload = {
        'username': username,
        'role': USERS[username]['role'],
        'exp': int((now + timedelta(hours=TOKEN_EXPIRE_HOURS)).timestamp()),
        'iat': int(now.timestamp())
    }

    # Create JWT header
    header = {
        'alg': 'HS256',
        'typ': 'JWT'
    }

    # Encode header and payload
    header_encoded = base64url_encode(json.dumps(header, separators=(',', ':')).encode('utf-8'))
    payload_encoded = base64url_encode(json.dumps(payload, separators=(',', ':')).encode('utf-8'))

    # Create signature
    message = f"{header_encoded}.{payload_encoded}".encode('utf-8')
    signature = hmac.new(SECRET_KEY.encode('utf-8'), message, hashlib.sha256).digest()
    signature_encoded = base64url_encode(signature)

    # Combine all parts
    return f"{header_encoded}.{payload_encoded}.{signature_encoded}"

def verify_token(token: str) -> Optional[Dict]:
    """Verify JWT token and return payload if valid"""
    try:
        # Split token into parts
        parts = token.split('.')
        if len(parts) != 3:
            return None

        header_encoded, payload_encoded, signature_encoded = parts

        # Verify signature
        message = f"{header_encoded}.{payload_encoded}".encode('utf-8')
        expected_signature = hmac.new(SECRET_KEY.encode('utf-8'), message, hashlib.sha256).digest()
        expected_signature_encoded = base64url_encode(expected_signature)

        if not hmac.compare_digest(signature_encoded, expected_signature_encoded):
            return None

        # Decode payload
        payload_bytes = base64url_decode(payload_encoded)
        payload = json.loads(payload_bytes.decode('utf-8'))

        # Check expiration
        if 'exp' in payload and payload['exp'] < datetime.now(timezone.utc).timestamp():
            return None

        return payload

    except (ValueError, json.JSONDecodeError, KeyError):
        return None

def auth_required(f):
    """Authentication middleware decorator"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is required'}), 401

        # Remove 'Bearer ' prefix if present
        if token.startswith('Bearer '):
            token = token[7:]

        payload = verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401

        g.current_user = payload
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    """Admin role required decorator"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(g, 'current_user') or g.current_user.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated

def handle_trader_operation(operation_name: str, operation_func, *args, **kwargs):
    """Handle trading operations with error handling"""
    try:
        trader = Trader.get_instance()
        if not trader.is_ready():
            app_logger.error(f"handle_trader_operation: operation_name={operation_name}, Trader not connected or ready")
            return jsonify({'error': 'Trader not connected or ready'}), 400

        result = operation_func(*args, **kwargs)
        app_logger.info(f"handle_trader_operation: operation_name={operation_name}, result={result}")
        return jsonify({'success': True, 'data': result})

    except NotConnectError:
        app_logger.error(f"handle_trader_operation: operation_name={operation_name}, Trading connection not established")
        return jsonify({'error': 'Trading connection not established'}), 503
    except Exception as e:
        import traceback
        app_logger.error(f"handle_trader_operation: operation_name={operation_name}, error={str(e)}")
        app_logger.error("调用栈追踪:\n" + "\n".join(traceback.format_exc().splitlines()))
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    if username not in USERS:
        return jsonify({'error': 'Invalid credentials'}), 401

    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    if USERS[username]['password'] != hashed_password:
        return jsonify({'error': 'Invalid credentials'}), 401

    token = generate_token(username)
    return jsonify({
        'success': True,
        'token': token,
        'user': {
            'username': username,
            'role': USERS[username]['role']
        }
    })

@app.route('/api/auth/verify', methods=['GET'])
@auth_required
def verify():
    """Verify token endpoint"""
    return jsonify({
        'success': True,
        'user': {
            'username': g.current_user['username'],
            'role': g.current_user['role']
        }
    })

@app.route('/api/trade/place_order', methods=['POST'])
@auth_required
def place_order():
    """Place a new order"""
    data = request.get_json()

    # Validate required fields
    required_fields = ['instrument_id', 'volume', 'price', 'direction', 'price_type']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    instrument_id = data['instrument_id']
    direction = data['direction']  # 'buy' or 'sell'
    volume = int(data['volume'])
    price_type = data['price_type']
    price = float(data['price'])

    if direction != 'buy' and direction != 'sell':
        app_logger.error(f"unsupported direction: {direction}")
        return jsonify({'error': 'unsupported direction'}), 500

    if price_type != 'market' and price_type != 'limit':
        app_logger.error(f"unsupported price_type: {direction}")
        return jsonify({'error': 'unsupported price_type'}), 500

    xt_stock_code = libs.xt_adapter.to_xt_instrument_id(instrument_id)
    xt_order_type = xtconstant.STOCK_BUY if direction == 'buy' else xtconstant.STOCK_SELL
    xt_price_type = xtconstant.FIX_PRICE if price_type == 'limit' else xtconstant.LATEST_PRICE

    strategy_name = data.get('strategy_name', '')
    order_remark = data.get('order_remark', '')

    app_logger.info(f"place_order: instrument_id={instrument_id}, volume={volume}, price={price}, direction={direction}, price_type={price_type}, strategy_name={strategy_name}")
    app_logger.info(f"place_order: xt adapter xt_stock_code={xt_stock_code}, volume={volume}, price={price}, xt_order_type={xt_order_type}, xt_price_type={xt_price_type}, strategy_name={strategy_name}")
    # return jsonify({'error': 'order_type must be "buy" or "sell"'}), 400

    def place_order_operation():
        trader = Trader.get_instance()
        return trader.place_order(
            stock_code=xt_stock_code,
            order_type=xt_order_type,
            order_volume=volume,
            price_type=xt_price_type,
            price=price,
            strategy_name=strategy_name,
            order_remark=order_remark
        )

    try:
        return handle_trader_operation('place_order_operation', place_order_operation)
    except Exception as e:
        import traceback
        app_logger.error(f"place_order: {e}")
        app_logger.error("调用栈追踪:\n" + "\n".join(traceback.format_exc().splitlines()))

    app_logger.error(f"unknow error")
    return jsonify({'error': 'unknow error'}), 500

@app.route('/api/trade/cancel_order', methods=['POST'])
@auth_required
def cancel_order(order_id):
    """Cancel an existing order"""
    def cancel_operation():
        trader = Trader.get_instance()
        result = trader.xt_trader.cancel_order_stock(trader.account, order_id)
        return {'cancel_result': result}

    return handle_trader_operation('cancel_order', cancel_operation)

@app.route('/api/trade/orders', methods=['GET'])
@auth_required
def get_orders():
    """Get all orders"""
    cancelable_only = request.args.get('cancelable_only', 'false').lower() == 'true'

    def get_orders_operation():
        trader = Trader.get_instance()
        return trader.query_stock_orders(cancelable_only=cancelable_only)

    return handle_trader_operation('get_orders', get_orders_operation)

@app.route('/api/trade/trades', methods=['GET'])
@auth_required
def get_trades():
    """Get all trades"""
    def get_trades_operation():
        trader = Trader.get_instance()
        return trader.query_stock_trades()

    return handle_trader_operation('get_trades', get_trades_operation)

@app.route('/api/trade/positions', methods=['GET'])
@auth_required
def get_positions():
    """Get current positions"""
    def get_positions_operation():
        trader = Trader.get_instance()
        positions = trader.xt_trader.query_stock_positions(trader.account)
        return [trader.xt_trader.position_to_dict(pos) for pos in positions]

    return handle_trader_operation('get_positions', get_positions_operation)

@app.route('/api/trade/account', methods=['GET'])
@auth_required
def get_account_info():
    """Get account information"""
    def get_account_operation():
        trader = Trader.get_instance()
        asset = trader.query_asset()
        return {
            'account_id': asset.account_id,
            'account_type': asset.account_type,
            'account_type_name': asset.account_type_name,
            'cash': asset.cash,
            'frozen_cash': asset.frozen_cash,
            'market_value': asset.market_value,
            'total_asset': asset.total_asset
        }

    return handle_trader_operation('get_account_info', get_account_operation)

@app.route('/api/utils/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        trader = Trader.get_instance()
        status = {
            'service': 'healthy',
            'trader_connected': trader.connected,
            'trader_registered': trader.registed,
            'account_ready': trader.is_ready()
        }
        return jsonify(status)
    except Exception as e:
        return jsonify({
            'service': 'healthy',
            'trader_error': str(e)
        }), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize trader
    trader = Trader.get_instance()
    trader.start()

    # Wait for trader to be ready
    import time
    print("Waiting for trader to connect...")
    while not trader.is_ready():
        time.sleep(1)
    print("Trader is ready. Starting Flask server...")

    # Use localhost and a different port to avoid permission issues
    app.run(host='127.0.0.1', port=5678, debug=True)
