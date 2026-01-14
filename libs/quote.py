"""
Created by 满仓干 on - 2025/03/10.
"""

"""
免责声明: 
本程序仅供学习交流使用，在实盘使用本程序造成的投资上(不仅限于)的任何损失与程序作者无任何关系, 同意才能使用
运行本程序即同意上述免责声明 
"""

import datetime
import threading
from typing import Optional
from xtquant import xtdata
from libs.config_loader import get_config
from libs.models import QuoteOnline
import config as config
from libs.context import Context
from libs.trader import Trader
import strategy

import libs.logger as logger

app_logger = logger.get_app_logger()
_config = get_config()


class Quote:
    _instance: Optional["Quote"] = None
    lock = threading.Lock()

    def __init__(self):
        xtdata.enable_hello = False
        self.context = Context.get_instance()

    def on_data(self, datas):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        start_time = _config.trading_start_time
        end_time = _config.trading_end_time
        # 从start_time开始，是为了避免涨停开盘，然后快速下杀的情况
        # 本来一字板就很难打到，这边就风控优先了
        if now <= start_time or now >= end_time:
            app_logger.info(f"非交易时段, [{start_time} ~ {end_time}]")
            return

        trader = Trader.get_instance()
        if not trader.connected or not trader.registed:
            app_logger.error("尚未连接到QMT或回调注册尚未完成")

        for stock_code in datas:
            data = datas.get(stock_code)
            quote = QuoteOnline.load_from_dict(stock_code, data)
            self.context.quotes_onine[stock_code] = quote
            strategy.action(quote)

    def start(self):
        # 初始化策略模块，让各策略注册订阅代码
        strategy.init()

        # 获取所有策略注册的订阅代码
        stock_codes = self.context.get_all_subscribe_codes()
        if len(stock_codes) > 0:
            app_logger.info(f"订阅行情代码列表: {stock_codes}")
            xtdata.subscribe_whole_quote(stock_codes, callback=self.on_data)
        else:
            app_logger.warning(f"未能找到需要订阅的标的")

    @classmethod
    def get_instance(cls) -> "Quote":
        if cls._instance != None:
            return cls._instance

        with cls.lock:
            if not cls._instance:
                cls._instance = Quote()
            return cls._instance
