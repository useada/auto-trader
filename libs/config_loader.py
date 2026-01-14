"""
Created by 满仓干 on - 2025/03/10.
"""

"""
免责声明:
本程序仅供学习交流使用，在实盘使用本程序造成的投资上(不仅限于)的任何损失与程序作者无任何关系, 同意才能使用
运行本程序即同意上述免责声明
"""

import os
from typing import Any, Dict, List, Optional

# Python 3.11+ 使用内置tomllib，否则使用tomli
try:
    import tomllib
except ImportError:
    import tomli as tomllib


class Config:
    """配置管理类（单例）"""
    _instance: Optional["Config"] = None
    _config: Dict[str, Any] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self, config_path: str = "config.toml") -> None:
        """加载TOML配置文件"""
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"配置文件不存在: {config_path}")

        with open(config_path, "rb") as f:
            self._config = tomllib.load(f)

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值，支持点分隔的嵌套键
        例如: config.get("strategy.board.csv_file")
        """
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    # QMT配置
    @property
    def qmt_path(self) -> str:
        return self.get("qmt.path", "")

    @property
    def qmt_account_id(self) -> str:
        return self.get("qmt.account_id", "")

    @property
    def qmt_account_type(self) -> str:
        return self.get("qmt.account_type", "STOCK")

    # 策略配置
    @property
    def enabled_strategies(self) -> List[str]:
        return self.get("strategy.enabled", [])

    def is_strategy_enabled(self, strategy_name: str) -> bool:
        """检查策略是否启用"""
        return strategy_name in self.enabled_strategies

    # 打板策略配置
    @property
    def board_csv_file(self) -> str:
        return self.get("strategy.board.csv_file", "stocks.csv")

    @property
    def board_default_buy_size(self) -> int:
        return self.get("strategy.board.default_buy_size", 100)

    @property
    def board_max_5day_rise(self) -> float:
        return self.get("strategy.board.max_5day_rise", 20)

    @property
    def board_min_seal_amount(self) -> float:
        return self.get("strategy.board.min_seal_amount", 10000000)

    # 可转债策略配置
    @property
    def convertible_bond_csv_file(self) -> str:
        return self.get("strategy.convertible_bond.csv_file", "convertible_bonds.csv")

    @property
    def convertible_bond_default_buy_amount(self) -> float:
        return self.get("strategy.convertible_bond.default_buy_amount", 10000)

    @property
    def convertible_bond_min_buy_size(self) -> int:
        return self.get("strategy.convertible_bond.min_buy_size", 10)

    # 交易时间配置
    @property
    def trading_start_time(self) -> str:
        return self.get("trading.start_time", "09:31:00")

    @property
    def trading_end_time(self) -> str:
        return self.get("trading.end_time", "14:55:00")

    # 日志配置
    @property
    def log_dir(self) -> str:
        return self.get("logging.log_dir", "logs")


def get_config() -> Config:
    """获取配置实例"""
    return Config()
