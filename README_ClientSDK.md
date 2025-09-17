# Auto Trader Client SDK

基于Flask API的Python客户端SDK，为自动化交易系统提供简洁的编程接口。

## 特性

- 🔄 **完整的API覆盖**: 支持所有Flask API接口
- 🔐 **JWT认证**: 自动处理token获取和刷新
- 🛡️ **错误处理**: 完善的异常处理机制
- 📊 **数据结构**: 类型友好的数据类
- ⚡ **会话管理**: 持久化HTTP会话
- 🔍 **状态监控**: 系统健康状态检查

## 安装依赖

```bash
pip install requests
```

## 快速开始

### 基础使用

```python
from client_sdk import AutoTraderClient, OrderType, OrderRequest

# 创建客户端
client = AutoTraderClient("http://localhost:5000")

# 登录
user = client.login("admin", "admin123")
print(f"登录成功: {user.username}")

# 等待系统就绪
client.wait_until_ready()

# 查询账户信息
account = client.get_account_info()
print(f"总资产: {account.total_asset}")
```

### 便捷创建

```python
from client_sdk import create_client

# 一键创建已认证的客户端
client = create_client("http://localhost:5000", "admin", "admin123")
```

### 下单示例

```python
# 创建买单
buy_order = OrderRequest(
    stock_code="000001.SZ",
    volume=100,
    price=10.50,
    order_type=OrderType.BUY,
    strategy_name="my_strategy",
    order_remark="测试买单"
)

# 执行下单
result = client.place_order(buy_order)
print(f"下单结果: {result}")
```

## API参考

### AutoTraderClient

主要的客户端类，提供所有交易操作方法。

#### 构造函数

```python
AutoTraderClient(base_url="http://localhost:5000", timeout=30)
```

#### 认证方法

- `login(username, password)` - 用户登录
- `verify_token()` - 验证当前令牌

#### 交易操作

- `place_order(order_request)` - 下单
- `cancel_order(order_id)` - 撤单

#### 查询方法

- `get_orders(cancelable_only=False)` - 查询订单
- `get_trades()` - 查询成交记录
- `get_positions()` - 查询持仓
- `get_account_info()` - 查询账户信息

#### 系统方法

- `health_check()` - 健康检查
- `wait_until_ready(timeout=60)` - 等待系统就绪
- `is_ready()` - 检查是否就绪

### 数据类

#### OrderRequest

```python
@dataclass
class OrderRequest:
    stock_code: str        # 股票代码
    volume: int           # 数量
    price: float          # 价格
    order_type: OrderType # 订单类型
    price_type: int = None      # 价格类型
    strategy_name: str = ""      # 策略名称
    order_remark: str = ""       # 订单备注
```

#### AccountInfo

```python
@dataclass
class AccountInfo:
    account_id: str
    account_type: int
    account_type_name: str
    cash: float
    frozen_cash: float
    market_value: float
    total_asset: float
```

#### User

```python
@dataclass
class User:
    username: str
    role: str
```

### 枚举

#### OrderType

```python
class OrderType(Enum):
    BUY = "buy"
    SELL = "sell"
```

### 异常类

- `AutoTraderError` - 基础异常
- `AuthenticationError` - 认证错误
- `TradingError` - 交易错误
- `ConnectionError` - 连接错误

## 完整示例

### 简单交易流程

```python
from client_sdk import AutoTraderClient, OrderType, OrderRequest

def simple_trading():
    try:
        # 创建并认证客户端
        client = AutoTraderClient("http://localhost:5000")
        client.login("admin", "admin123")

        # 等待就绪
        client.wait_until_ready()

        # 查询账户
        account = client.get_account_info()
        print(f"可用资金: {account.cash}")

        # 下单
        order = OrderRequest(
            stock_code="000001.SZ",
            volume=100,
            price=10.50,
            order_type=OrderType.BUY
        )

        result = client.place_order(order)
        print(f"下单成功: {result}")

        # 查询订单状态
        orders = client.get_orders()
        print(f"当前订单: {len(orders)}")

    except Exception as e:
        print(f"操作失败: {e}")
```

### 批量操作

```python
from client_sdk import create_client

def batch_operations():
    client = create_client("http://localhost:5000", "admin", "admin123")

    # 批量下单
    orders = [
        OrderRequest("000001.SZ", 100, 10.50, OrderType.BUY),
        OrderRequest("000002.SZ", 200, 15.30, OrderType.BUY),
    ]

    results = []
    for order in orders:
        try:
            result = client.place_order(order)
            results.append(result)
            print(f"订单提交成功: {order.stock_code}")
        except Exception as e:
            print(f"订单提交失败 {order.stock_code}: {e}")

    return results
```

### 监控脚本

```python
import time
from client_sdk import create_client

def monitor_system():
    client = create_client("http://localhost:5000", "admin", "admin123")

    while True:
        try:
            # 检查系统状态
            health = client.health_check()
            print(f"系统状态: {health}")

            if client.is_ready():
                # 获取账户信息
                account = client.get_account_info()
                print(f"总资产: {account.total_asset:.2f}")

                # 获取持仓
                positions = client.get_positions()
                print(f"持仓数量: {len(positions)}")

            time.sleep(30)  # 30秒检查一次

        except KeyboardInterrupt:
            print("监控停止")
            break
        except Exception as e:
            print(f"监控错误: {e}")
            time.sleep(5)
```

## 配置说明

### 环境变量

- `AUTO_TRADER_URL` - API服务器地址（默认: http://localhost:5000）

### 默认用户

- 管理员: `admin` / `admin123`
- 交易员: `trader` / `trader123`

## 最佳实践

### 1. 错误处理

```python
from client_sdk import AuthenticationError, TradingError, ConnectionError

try:
    client.login("admin", "admin123")
    result = client.place_order(order_request)
except AuthenticationError as e:
    print(f"认证失败: {e}")
except TradingError as e:
    print(f"交易失败: {e}")
except ConnectionError as e:
    print(f"连接失败: {e}")
```

### 2. 资源管理

```python
# 使用with语句确保资源清理
from client_sdk import AutoTraderClient

with AutoTraderClient() as client:
    client.login("admin", "admin123")
    # 执行操作
```

### 3. 重试机制

```python
import time

def retry_operation(client, operation, max_retries=3):
    for i in range(max_retries):
        try:
            return operation()
        except ConnectionError:
            if i == max_retries - 1:
                raise
            time.sleep(2 ** i)  # 指数退避
```

## 运行示例

```bash
# 运行基础示例
python client_example.py

# 运行监控示例
python monitoring_example.py
```

## 注意事项

1. **网络安全**: 生产环境请使用HTTPS
2. **密钥管理**: 不要在代码中硬编码密码
3. **错误处理**: 始终处理可能的异常
4. **连接管理**: 合理使用连接池和会话
5. **日志记录**: 建议添加适当的日志记录

## 更新日志

### v1.0.0
- 初始版本
- 支持所有基本交易操作
- 完整的错误处理机制
- 类型友好的数据结构