"""
Auto Trader Client SDK
基于Flask API的客户端SDK，提供Python接口访问交易系统
"""

import requests
import json
import time
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum


class Direction(Enum):
    """订单类型枚举"""
    BUY = "buy"
    SELL = "sell"

class PriceType(Enum):
    """价格类型枚举"""
    Market = "market"
    Limit = "limit"

class AutoTraderError(Exception):
    """Auto Trader基础异常类"""
    def __init__(self, message: str, status_code: int = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class AuthenticationError(AutoTraderError):
    """认证异常"""
    pass


class TradingError(AutoTraderError):
    """交易异常"""
    pass


class ConnectionError(AutoTraderError):
    """连接异常"""
    pass


@dataclass
class User:
    """用户信息"""
    username: str
    role: str


@dataclass
class AccountInfo:
    """账户信息"""
    account_id: str
    account_type: int
    account_type_name: str
    cash: float
    frozen_cash: float
    market_value: float
    total_asset: float


@dataclass
class OrderRequest:
    """下单请求"""
    instrument_id: str
    volume: int
    price: float
    direction: Direction
    price_type: PriceType
    strategy_name: str = ""
    order_remark: str = ""

    def to_dict(self) -> Dict:
        data = asdict(self)
        data['direction'] = self.direction.value
        data['price_type'] = self.price_type.value
        return data


class AutoTraderClient:
    """Auto Trader客户端主类"""

    def __init__(self, base_url: str = "http://localhost:5000", timeout: int = 30):
        """
        初始化客户端

        Args:
            base_url: API服务器地址
            timeout: 请求超时时间(秒)
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.token = None
        self.user = None
        self.session = requests.Session()

        # 设置请求头
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'AutoTraderClient/1.0'
        })

    def _make_request(self, method: str, endpoint: str,
                     data: Dict = None, params: Dict = None,
                     require_auth: bool = True) -> Dict:
        """
        发送HTTP请求

        Args:
            method: HTTP方法
            endpoint: API端点
            data: 请求数据
            params: 查询参数
            require_auth: 是否需要认证

        Returns:
            响应数据

        Raises:
            AutoTraderError: API请求失败
        """
        url = f"{self.base_url}{endpoint}"
        headers = {}

        if require_auth:
            if not self.token:
                raise AuthenticationError("Authentication token required")
            headers['Authorization'] = f'Bearer {self.token}'

        try:
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                params=params,
                headers=headers,
                timeout=self.timeout
            )

            # 解析响应
            try:
                response_data = response.json()
            except json.JSONDecodeError:
                raise AutoTraderError(f"Invalid JSON response: {response.text}", response.status_code)

            # 检查错误响应
            if not response.ok:
                error_message = response_data.get('error', f'HTTP {response.status_code}')

                if response.status_code == 401:
                    raise AuthenticationError(error_message, response.status_code)
                elif response.status_code == 403:
                    raise AuthenticationError(f"Access denied: {error_message}", response.status_code)
                elif response.status_code == 503:
                    raise ConnectionError(error_message, response.status_code)
                elif response.status_code >= 500:
                    raise AutoTraderError(f"Server error: {error_message}", response.status_code)
                else:
                    raise AutoTraderError(error_message, response.status_code)

            return response_data

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Connection failed: {str(e)}")
        except Exception as e:
            if isinstance(e, AutoTraderError):
                raise e
            raise AutoTraderError(f"Unexpected error: {str(e)}")

    def login(self, username: str, password: str) -> User:
        """
        用户登录

        Args:
            username: 用户名
            password: 密码

        Returns:
            用户信息

        Raises:
            AuthenticationError: 认证失败
        """
        data = {
            'username': username,
            'password': password
        }

        response = self._make_request('POST', '/api/auth/login', data=data, require_auth=False)

        if response.get('success'):
            self.token = response['token']
            user_data = response['user']
            self.user = User(
                username=user_data['username'],
                role=user_data['role']
            )
            return self.user
        else:
            raise AuthenticationError(response.get('error', 'Login failed'))

    def verify_token(self) -> User:
        """
        验证当前令牌

        Returns:
            用户信息

        Raises:
            AuthenticationError: 令牌无效
        """
        response = self._make_request('GET', '/api/auth/verify')

        if response.get('success'):
            user_data = response['user']
            self.user = User(
                username=user_data['username'],
                role=user_data['role']
            )
            return self.user
        else:
            raise AuthenticationError(response.get('error', 'Token verification failed'))

    def place_order(self, order_request: OrderRequest) -> Dict:
        """
        下单

        Args:
            order_request: 订单请求对象

        Returns:
            订单响应数据

        Raises:
            TradingError: 下单失败
        """
        response = self._make_request(
            'POST',
            '/api/trade/place_order',
            data=order_request.to_dict()
        )

        if response.get('success'):
            return response['data']
        else:
            raise TradingError(response.get('error', 'Place order failed'))

    def cancel_order(self, order_id: str) -> Dict:
        """
        撤单

        Args:
            order_id: 订单ID

        Returns:
            撤单结果

        Raises:
            TradingError: 撤单失败
        """
        endpoint = f'/api/trade/cancel_order/{order_id}'
        response = self._make_request('POST', endpoint)

        if response.get('success'):
            return response['data']
        else:
            raise TradingError(response.get('error', 'Cancel order failed'))

    def get_orders(self, cancelable_only: bool = False) -> List[Dict]:
        """
        查询订单

        Args:
            cancelable_only: 是否只返回可撤销订单

        Returns:
            订单列表

        Raises:
            TradingError: 查询失败
        """
        params = {'cancelable_only': str(cancelable_only).lower()}
        response = self._make_request('GET', '/api/trade/orders', params=params)

        if response.get('success'):
            return response['data']
        else:
            raise TradingError(response.get('error', 'Get orders failed'))

    def get_trades(self) -> List[Dict]:
        """
        查询成交记录

        Returns:
            成交记录列表

        Raises:
            TradingError: 查询失败
        """
        response = self._make_request('GET', '/api/trade/trades')

        if response.get('success'):
            return response['data']
        else:
            raise TradingError(response.get('error', 'Get trades failed'))

    def get_positions(self) -> List[Dict]:
        """
        查询持仓

        Returns:
            持仓列表

        Raises:
            TradingError: 查询失败
        """
        response = self._make_request('GET', '/api/trade/positions')

        if response.get('success'):
            return response['data']
        else:
            raise TradingError(response.get('error', 'Get positions failed'))

    def get_account_info(self) -> AccountInfo:
        """
        查询账户信息

        Returns:
            账户信息

        Raises:
            TradingError: 查询失败
        """
        response = self._make_request('GET', '/api/trade/account')

        if response.get('success'):
            data = response['data']
            return AccountInfo(**data)
        else:
            raise TradingError(response.get('error', 'Get account info failed'))

    def health_check(self) -> Dict:
        """
        健康检查

        Returns:
            系统状态信息
        """
        return self._make_request('GET', '/api/utils/health', require_auth=False)

    def wait_until_ready(self, timeout: int = 60, check_interval: int = 2) -> bool:
        """
        等待交易系统就绪

        Args:
            timeout: 超时时间(秒)
            check_interval: 检查间隔(秒)

        Returns:
            是否就绪

        Raises:
            ConnectionError: 超时或连接失败
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                status = self.health_check()
                if status.get('trader_connected') and status.get('account_ready'):
                    return True
            except Exception:
                pass

            time.sleep(check_interval)

        raise ConnectionError(f"Trading system not ready after {timeout} seconds")

    def is_ready(self) -> bool:
        """
        检查交易系统是否就绪

        Returns:
            是否就绪
        """
        try:
            status = self.health_check()
            return status.get('trader_connected') and status.get('account_ready')
        except Exception:
            return False


# 便捷函数
def create_client(base_url: str = "http://localhost:5000",
                username: str = None, password: str = None) -> AutoTraderClient:
    """
    创建并认证客户端

    Args:
        base_url: API服务器地址
        username: 用户名
        password: 密码

    Returns:
        已认证的客户端实例
    """
    client = AutoTraderClient(base_url)

    if username and password:
        client.login(username, password)

    return client


# 常用常量
DEFAULT_USERS = {
    'admin': 'admin123',
    'trader': 'trader123'
}
