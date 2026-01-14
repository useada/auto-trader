"""
Created by 满仓干 on - 2025/03/10.
"""

"""
免责声明:
本程序仅供学习交流使用，在实盘使用本程序造成的投资上(不仅限于)的任何损失与程序作者无任何关系, 同意才能使用
运行本程序即同意上述免责声明
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from libs.config_loader import get_config, Config
from libs.context import Context
from libs.models import QuoteOnline
from libs.trader import Trader
import libs.logger as logger

app_logger = logger.get_app_logger()


class BaseStrategy(ABC):
    """
    策略基类

    所有策略都应该继承此类并实现以下方法：
    - name: 策略名称（属性）
    - get_subscribe_codes: 获取需要订阅的行情代码
    - should_handle: 判断是否应该处理该行情
    - on_quote: 处理行情的主逻辑
    """

    def __init__(self):
        self._config: Config = get_config()
        self._context: Context = Context.get_instance()
        self._trader: Trader = Trader.get_instance()
        self._logger = app_logger

    @property
    @abstractmethod
    def name(self) -> str:
        """策略名称，用于配置文件中启用/禁用"""
        pass

    @property
    def config(self) -> Config:
        """获取配置对象"""
        return self._config

    @property
    def context(self) -> Context:
        """获取上下文对象"""
        return self._context

    @property
    def trader(self) -> Trader:
        """获取交易对象"""
        return self._trader

    def is_enabled(self) -> bool:
        """检查策略是否启用"""
        return self._config.is_strategy_enabled(self.name)

    @abstractmethod
    def get_subscribe_codes(self) -> List[str]:
        """
        获取该策略需要订阅的行情代码列表

        Returns:
            需要订阅的代码列表
        """
        pass

    def register_subscriptions(self) -> None:
        """注册该策略的行情订阅"""
        if not self.is_enabled():
            return

        codes = self.get_subscribe_codes()
        if codes:
            self._context.register_subscribe_codes(self.name, codes)
            self.log_info(f"注册订阅代码: {codes}")

    @abstractmethod
    def should_handle(self, quote: QuoteOnline) -> bool:
        """
        判断是否应该处理该行情

        Args:
            quote: 行情数据

        Returns:
            是否处理该行情
        """
        pass

    @abstractmethod
    def on_quote(self, quote: QuoteOnline) -> None:
        """
        处理行情的主逻辑

        Args:
            quote: 行情数据
        """
        pass

    def execute(self, quote: Optional[QuoteOnline]) -> bool:
        """
        执行策略

        Args:
            quote: 行情数据

        Returns:
            是否处理了该行情
        """
        if quote is None:
            return False

        if not self.is_enabled():
            return False

        if not self.should_handle(quote):
            return False

        self.on_quote(quote)
        return True

    def log_info(self, message: str) -> None:
        """记录信息日志"""
        self._logger.info(f"[{self.name}] {message}")

    def log_warning(self, message: str) -> None:
        """记录警告日志"""
        self._logger.warning(f"[{self.name}] {message}")

    def log_error(self, message: str) -> None:
        """记录错误日志"""
        self._logger.error(f"[{self.name}] {message}")
