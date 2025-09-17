"""
Auto Trader Client SDK 使用示例
演示如何使用客户端SDK进行交易操作
"""

# 配置
API_BASE_URL = "http://127.0.0.1:5678"  # Flask API 服务器地址
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"

from client_sdk import (
    AutoTraderClient, OrderType, OrderRequest, create_client,
    AuthenticationError, TradingError, ConnectionError
)
import time


def basic_usage_example():
    """基础使用示例"""
    print("=== 基础使用示例 ===")

    try:
        # 1. 创建客户端
        client = AutoTraderClient(API_BASE_URL)

        # 2. 登录
        print("正在登录...")
        user = client.login(DEFAULT_USERNAME, DEFAULT_PASSWORD)
        print(f"登录成功: {user.username} ({user.role})")

        # 3. 检查系统状态
        print("检查系统状态...")
        health = client.health_check()
        print(f"系统状态: {health}")

        # 4. 等待系统就绪
        print("等待交易系统就绪...")
        if client.wait_until_ready(timeout=30):
            print("交易系统已就绪")

        # 5. 查询账户信息
        print("查询账户信息...")
        account = client.get_account_info()
        print(f"账户总资产: {account.total_asset:.2f}")
        print(f"可用资金: {account.cash:.2f}")
        print(f"持仓市值: {account.market_value:.2f}")

        # 6. 查询持仓
        print("查询持仓...")
        positions = client.get_positions()
        print(f"当前持仓数量: {len(positions)}")

        # 7. 查询订单
        print("查询订单...")
        orders = client.get_orders()
        print(f"当前订单数量: {len(orders)}")

        return True

    except AuthenticationError as e:
        print(f"认证错误: {e}")
    except TradingError as e:
        print(f"交易错误: {e}")
    except ConnectionError as e:
        print(f"连接错误: {e}")
    except Exception as e:
        print(f"未知错误: {e}")

    return False


def trading_example():
    """交易操作示例"""
    print("\n=== 交易操作示例 ===")

    try:
        # 使用便捷函数创建已认证的客户端
        client = create_client(API_BASE_URL, DEFAULT_USERNAME, DEFAULT_PASSWORD)

        # 等待系统就绪
        client.wait_until_ready()

        # 创建买单请求
        buy_order = OrderRequest(
            stock_code="000001.SZ",
            volume=100,
            price=10.50,
            order_type=OrderType.BUY,
            strategy_name="example_strategy",
            order_remark="测试买单"
        )

        print(f"准备下单: {buy_order.stock_code} {buy_order.volume}股 @{buy_order.price}")

        # 执行下单
        result = client.place_order(buy_order)
        print(f"下单成功: {result}")

        # 等待一段时间后查询订单状态
        time.sleep(2)
        orders = client.get_orders()
        print(f"当前订单数量: {len(orders)}")

        # 如果有可撤销的订单，尝试撤销第一个
        cancelable_orders = client.get_orders(cancelable_only=True)
        if cancelable_orders:
            first_order = cancelable_orders[0]
            order_id = first_order.get('order_id')
            if order_id:
                print(f"撤销订单: {order_id}")
                cancel_result = client.cancel_order(order_id)
                print(f"撤单结果: {cancel_result}")

        return True

    except Exception as e:
        print(f"交易操作失败: {e}")
        return False


def monitoring_example():
    """监控示例"""
    print("\n=== 监控示例 ===")

    try:
        client = create_client(API_BASE_URL, DEFAULT_USERNAME, DEFAULT_PASSWORD)

        # 持续监控系统状态
        for i in range(5):
            health = client.health_check()
            print(f"检查 {i+1}: 交易器连接={health.get('trader_connected')}, "
                  f"账户就绪={health.get('account_ready')}")

            if client.is_ready():
                # 查询账户信息
                account = client.get_account_info()
                print(f"  账户总资产: {account.total_asset:.2f}")

                # 查询持仓
                positions = client.get_positions()
                print(f"  持仓数量: {len(positions)}")

                # 查询成交记录
                trades = client.get_trades()
                print(f"  成交记录数: {len(trades)}")

            time.sleep(3)

        return True

    except Exception as e:
        print(f"监控失败: {e}")
        return False


def error_handling_example():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")

    client = AutoTraderClient(API_BASE_URL)

    # 测试无效登录
    try:
        client.login("invalid_user", "wrong_password")
    except AuthenticationError as e:
        print(f"预期的认证错误: {e}")

    # 测试未认证的访问
    try:
        client.get_account_info()
    except AuthenticationError as e:
        print(f"预期的未认证错误: {e}")

    # 测试无效的下单请求
    try:
        client.login(DEFAULT_USERNAME, DEFAULT_PASSWORD)
        invalid_order = OrderRequest(
            stock_code="",  # 无效股票代码
            volume=0,       # 无效数量
            price=0,        # 无效价格
            order_type=OrderType.BUY
        )
        client.place_order(invalid_order)
    except TradingError as e:
        print(f"预期的交易错误: {e}")


def main():
    """主函数"""
    print("Auto Trader Client SDK 示例")
    print(f"请确保API服务器正在运行: {API_BASE_URL}\n")

    # 基础使用示例
    basic_usage_example()

    # 交易操作示例
    trading_example()

    # 监控示例
    monitoring_example()

    # 错误处理示例
    error_handling_example()

    print("\n示例执行完毕")


if __name__ == "__main__":
    main()
