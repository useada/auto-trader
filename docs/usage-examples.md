# 💡 使用示例

## 📖 概述

本文档提供了详细的 API 使用示例，包括各种编程语言的调用方式和实际应用场景。

## 🔧 准备工作

### 1. 启动服务

```bash
python xt_trade_hub.py
```

### 2. 获取认证 Token

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

响应示例：
```json
{
    "success": true,
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "username": "admin",
        "role": "admin"
    }
}
```

## 🐍 Python 示例

### 基础设置

```python
import requests
import json

# API 基础配置
BASE_URL = "http://localhost:5000"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": "Bearer YOUR_TOKEN_HERE"
}

def api_request(method, endpoint, data=None):
    """统一的 API 请求函数"""
    url = f"{BASE_URL}{endpoint}"

    if method == "GET":
        response = requests.get(url, headers=HEADERS)
    elif method == "POST":
        response = requests.post(url, headers=HEADERS, json=data)
    elif method == "DELETE":
        response = requests.delete(url, headers=HEADERS)

    return response.json()
```

### 账户信息查询

```python
def get_account_info():
    """查询账户信息"""
    result = api_request("GET", "/api/account")

    if result.get("success"):
        data = result["data"]
        print(f"账户ID: {data['account_id']}")
        print(f"可用资金: {data['cash']:.2f}")
        print(f"持仓市值: {data['market_value']:.2f}")
        print(f"总资产: {data['total_asset']:.2f}")
    else:
        print(f"查询失败: {result.get('error')}")

    return result

# 使用示例
account_info = get_account_info()
```

### 持仓查询

```python
def get_positions():
    """查询持仓信息"""
    result = api_request("GET", "/api/positions")

    if result.get("success"):
        positions = result["data"]
        print(f"持仓数量: {len(positions)}")

        for pos in positions:
            print(f"\n股票: {pos['stock_code']}")
            print(f"持仓: {pos['volume']}")
            print(f"可用: {pos['available_volume']}")
            print(f"市值: {pos['market_value']:.2f}")
            print(f"盈亏: {pos['profit']:.2f}")
    else:
        print(f"查询失败: {result.get('error')}")

    return result

# 使用示例
positions = get_positions()
```

### 下单操作

```python
def place_order(stock_code, volume, price, order_type="buy"):
    """下单操作"""
    order_data = {
        "stock_code": stock_code,
        "volume": volume,
        "price": price,
        "order_type": order_type,
        "price_type": 11,  # 限价
        "strategy_name": "Python示例策略",
        "order_remark": "API下单测试"
    }

    result = api_request("POST", "/api/orders", order_data)

    if result.get("success"):
        order = result["data"]
        print(f"下单成功，订单ID: {order['order_id']}")
        print(f"股票代码: {order['stock_code']}")
        print(f"交易数量: {order['stock_volume']}")
        print(f"委托价格: {order['price']}")
    else:
        print(f"下单失败: {result.get('error')}")

    return result

# 使用示例
# 买入下单
buy_result = place_order("000001.SZ", 100, 10.50, "buy")

# 卖出下单
sell_result = place_order("000001.SZ", 100, 10.80, "sell")
```

### 撤单操作

```python
def cancel_order(order_id):
    """撤单操作"""
    result = api_request("POST", f"/api/orders/{order_id}/cancel")

    if result.get("success"):
        print(f"撤单成功，订单ID: {order_id}")
    else:
        print(f"撤单失败: {result.get('error')}")

    return result

# 使用示例
cancel_result = cancel_order(123456)
```

### 订单查询

```python
def get_orders(cancelable_only=False):
    """查询订单"""
    endpoint = "/api/orders"
    if cancelable_only:
        endpoint += "?cancelable_only=true"

    result = api_request("GET", endpoint)

    if result.get("success"):
        orders = result["data"]
        print(f"订单数量: {len(orders)}")

        for order in orders:
            print(f"\n订单ID: {order['order_id']}")
            print(f"股票: {order['stock_code']}")
            print(f"状态: {order['order_status']}")
            print(f"数量: {order['order_volume']}")
            print(f"成交: {order['traded_volume']}")
            print(f"价格: {order['price']}")
    else:
        print(f"查询失败: {result.get('error')}")

    return result

# 使用示例
orders = get_orders()
```

### 完整交易示例

```python
def trading_strategy():
    """简单交易策略示例"""
    print("=== 开始交易策略 ===")

    # 1. 查询账户信息
    account = get_account_info()
    if not account.get("success"):
        return

    cash = account["data"]["cash"]
    print(f"可用资金: {cash:.2f}")

    # 2. 查询持仓
    positions = get_positions()

    # 3. 执行买入操作（示例）
    if cash > 10000:  # 如果资金充足
        print("\n执行买入操作...")
        buy_result = place_order("000001.SZ", 100, 10.50, "buy")

        if buy_result.get("success"):
            order_id = buy_result["data"]["order_id"]
            print(f"买入订单已提交，订单ID: {order_id}")

            # 等待订单成交
            import time
            time.sleep(5)

            # 查询订单状态
            orders = get_orders()

    # 4. 执行卖出操作（示例）
    if positions.get("success") and len(positions["data"]) > 0:
        print("\n执行卖出操作...")
        # 选择第一个持仓进行卖出
        position = positions["data"][0]
        if position["available_volume"] > 0:
            sell_result = place_order(
                position["stock_code"],
                position["available_volume"],
                position["last_price"],
                "sell"
            )

            if sell_result.get("success"):
                order_id = sell_result["data"]["order_id"]
                print(f"卖出订单已提交，订单ID: {order_id}")

                # 5. 撤单示例
                print("\n尝试撤单...")
                cancel_result = cancel_order(order_id)

    print("\n=== 交易策略完成 ===")

# 使用示例
# trading_strategy()
```

## 🌐 JavaScript (Fetch API) 示例

### 基础设置

```javascript
// API 配置
const API_BASE_URL = 'http://localhost:5000';
let authToken = '';

// 通用请求函数
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (authToken) {
        headers['Authorization'] = `Bearer ${authToken}`;
    }

    const response = await fetch(url, {
        headers,
        ...options
    });

    return await response.json();
}

// 登录获取 Token
async function login(username, password) {
    const result = await apiRequest('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ username, password })
    });

    if (result.success) {
        authToken = result.token;
        console.log('登录成功:', result.user);
    }

    return result;
}
```

### 账户查询

```javascript
async function getAccountInfo() {
    const result = await apiRequest('/api/account');

    if (result.success) {
        const data = result.data;
        console.log('账户信息:', {
            accountId: data.account_id,
            cash: data.cash,
            marketValue: data.market_value,
            totalAsset: data.total_asset
        });
    } else {
        console.error('查询失败:', result.error);
    }

    return result;
}
```

### 下单操作

```javascript
async function placeOrder(stockCode, volume, price, orderType) {
    const orderData = {
        stock_code: stockCode,
        volume: volume,
        price: price,
        order_type: orderType,
        price_type: 11, // 限价
        strategy_name: 'JavaScript示例策略',
        order_remark: 'API下单测试'
    };

    const result = await apiRequest('/api/orders', {
        method: 'POST',
        body: JSON.stringify(orderData)
    });

    if (result.success) {
        console.log('下单成功:', result.data);
    } else {
        console.error('下单失败:', result.error);
    }

    return result;
}
```

### 完整示例

```javascript
async function tradingExample() {
    try {
        // 1. 登录
        await login('admin', 'admin123');

        // 2. 查询账户
        await getAccountInfo();

        // 3. 查询持仓
        const positionsResult = await apiRequest('/api/positions');
        console.log('持仓信息:', positionsResult);

        // 4. 下单
        await placeOrder('000001.SZ', 100, 10.50, 'buy');

        // 5. 查询订单
        const ordersResult = await apiRequest('/api/orders');
        console.log('订单信息:', ordersResult);

    } catch (error) {
        console.error('交易过程中出现错误:', error);
    }
}

// 执行示例
// tradingExample();
```

## 🔧 cURL 示例

### 登录获取 Token

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### 账户查询

```bash
curl -X GET http://localhost:5000/api/account \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 持仓查询

```bash
curl -X GET http://localhost:5000/api/positions \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 下单操作

```bash
curl -X POST http://localhost:5000/api/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "stock_code": "000001.SZ",
    "volume": 100,
    "price": 10.50,
    "order_type": "buy",
    "price_type": 11,
    "strategy_name": "cURL示例策略",
    "order_remark": "API下单测试"
  }'
```

### 撤单操作

```bash
curl -X POST http://localhost:5000/api/orders/123456/cancel \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 📱 Postman 示例

### 1. 创建环境变量

在 Postman 中创建环境变量：
- `BASE_URL`: `http://localhost:5000`
- `TOKEN`: `{{login_response.token}}`

### 2. 登录请求

- **Method**: POST
- **URL**: `{{BASE_URL}}/api/auth/login`
- **Headers**: Content-Type: application/json
- **Body**:
```json
{
    "username": "admin",
    "password": "admin123"
}
```

### 3. 设置 Token

在 Tests 标签页中添加：
```javascript
pm.environment.set("TOKEN", pm.response.json().token);
```

### 4. 账户查询请求

- **Method**: GET
- **URL**: `{{BASE_URL}}/api/account`
- **Headers**: Authorization: Bearer {{TOKEN}}

## 🔄 WebSocket 示例

### 实时数据监听

```python
import asyncio
import websockets
import json

async def connect_websocket():
    uri = "ws://localhost:5000/ws/trading"

    async with websockets.connect(uri) as websocket:
        # 发送认证信息
        auth_message = {
            "type": "auth",
            "token": "YOUR_TOKEN_HERE"
        }
        await websocket.send(json.dumps(auth_message))

        # 监听消息
        async for message in websocket:
            data = json.loads(message)
            print(f"收到消息: {data}")

            # 处理不同类型的消息
            if data["type"] == "order_update":
                handle_order_update(data)
            elif data["type"] == "trade_update":
                handle_trade_update(data)
            elif data["type"] == "position_update":
                handle_position_update(data)

def handle_order_update(data):
    """处理订单更新"""
    order = data["order"]
    print(f"订单更新: {order['order_id']} - {order['order_status']}")

def handle_trade_update(data):
    """处理成交更新"""
    trade = data["trade"]
    print(f"成交更新: {trade['stock_code']} - {trade['traded_volume']}")

def handle_position_update(data):
    """处理持仓更新"""
    position = data["position"]
    print(f"持仓更新: {position['stock_code']} - {position['volume']}")

# 运行示例
# asyncio.get_event_loop().run_until_complete(connect_websocket())
```

## 🎯 实际应用场景

### 1. 自动化交易策略

```python
class TradingStrategy:
    def __init__(self, token):
        self.token = token
        self.positions = {}

    def run(self):
        """运行交易策略"""
        while True:
            try:
                # 1. 获取市场数据
                market_data = self.get_market_data()

                # 2. 分析数据
                signals = self.analyze_data(market_data)

                # 3. 执行交易
                self.execute_trades(signals)

                # 4. 更新持仓
                self.update_positions()

                # 5. 等待下次执行
                time.sleep(60)

            except Exception as e:
                print(f"策略执行错误: {e}")
                time.sleep(10)

    def get_market_data(self):
        """获取市场数据"""
        # 实现获取市场数据的逻辑
        pass

    def analyze_data(self, data):
        """分析数据生成交易信号"""
        # 实现分析逻辑
        signals = []
        return signals

    def execute_trades(self, signals):
        """执行交易"""
        for signal in signals:
            if signal['action'] == 'buy':
                place_order(signal['stock'], signal['volume'], signal['price'], 'buy')
            elif signal['action'] == 'sell':
                place_order(signal['stock'], signal['volume'], signal['price'], 'sell')

    def update_positions(self):
        """更新持仓信息"""
        positions = get_positions()
        if positions.get('success'):
            self.positions = {p['stock_code']: p for p in positions['data']}
```

### 2. 风险控制系统

```python
class RiskController:
    def __init__(self, max_position_value=100000, max_single_position=50000):
        self.max_position_value = max_position_value
        self.max_single_position = max_single_position

    def check_risk(self, order_data):
        """检查交易风险"""
        # 1. 检查账户风险
        account = get_account_info()
        if not account.get('success'):
            return False, "无法获取账户信息"

        # 2. 检查持仓风险
        positions = get_positions()
        total_value = sum(p['market_value'] for p in positions.get('data', []))

        # 3. 检查单笔订单风险
        order_value = order_data['volume'] * order_data['price']

        if total_value + order_value > self.max_position_value:
            return False, "超过最大持仓限制"

        if order_value > self.max_single_position:
            return False, "超过单笔订单限制"

        # 4. 检查资金充足性
        if order_data['order_type'] == 'buy':
            if account['data']['cash'] < order_value:
                return False, "资金不足"

        return True, "风险检查通过"
```

---

## 📞 技术支持

如果在使用过程中遇到问题，请：

1. 检查 API 响应的错误信息
2. 确认 Token 是否有效
3. 验证请求参数格式
4. 查看服务日志文件

---

## 🔗 相关链接

- [API 文档](api-reference.md)
- [安装指南](installation.md)
- [配置指南](configuration.md)
