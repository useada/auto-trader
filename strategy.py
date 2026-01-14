"""
Created by 满仓干 on - 2025/03/10.
"""

"""
免责声明:
本程序仅供学习交流使用，在实盘使用本程序造成的投资上(不仅限于)的任何损失与程序作者无任何关系, 同意才能使用
运行本程序即同意上述免责声明
"""

from typing import List, Optional

from strategies import BaseStrategy, BoardStrategy, ConvertibleBondStrategy
from libs.models import QuoteOnline
import libs.logger as logger

app_logger = logger.get_app_logger()

# 注册所有策略
_strategies: List[BaseStrategy] = [
    ConvertibleBondStrategy(),  # 可转债策略（优先级高）
    BoardStrategy(),            # 打板策略
]

# 是否已初始化
_initialized: bool = False


def init() -> None:
    """
    初始化所有策略，注册行情订阅
    需要在Quote.start()之前调用
    """
    global _initialized
    if _initialized:
        return

    app_logger.info("初始化策略模块...")
    for strategy in _strategies:
        strategy.register_subscriptions()

    enabled = get_enabled_strategies()
    app_logger.info(f"已启用的策略: {enabled}")
    _initialized = True


def action(quote: Optional[QuoteOnline]) -> None:
    """
    行情回调入口，遍历所有策略执行
    """
    if quote is None:
        return

    for strategy in _strategies:
        # 策略按顺序执行，如果某个策略处理了该行情，后续策略不再处理
        if strategy.execute(quote):
            break


def get_enabled_strategies() -> List[str]:
    """获取已启用的策略名称列表"""
    return [s.name for s in _strategies if s.is_enabled()]


def get_all_strategies() -> List[BaseStrategy]:
    """获取所有注册的策略"""
    return _strategies
