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
from typing import Optional, Dict
from xtquant import xtdata
from libs.models import QuoteOnline, Bar
import config as config
from libs.context import Context
# from libs.trader import Trader
from libs import xt_adapter
import strategy

import libs.logger as logger

app_logger = logger.get_app_logger()


class Quote:
    _instance: Optional["Quote"] = None
    lock = threading.Lock()

    def __init__(self):
        xtdata.enable_hello = False
        self.context = Context.get_instance()
        self.bars: Dict[str, Dict[str, Bar]] = {}  # {stock_code: {bar_type: Bar}}
        self.bar_intervals = ['1m', '5m', '15m']
        self.completed_bar_times: Dict[str, set] = {}  # {bar_type: set of completed bar_end times}
        self.stock_codes = set()  # 跟踪所有订阅的股票代码

    def _get_bar_time_range(self, quote_time: str, interval: str) -> tuple:
        dt = datetime.datetime.strptime(quote_time, "%Y-%m-%d %H:%M:%S")

        if interval == '1m':
            bar_start = dt.replace(second=0, microsecond=0)
            bar_end = bar_start + datetime.timedelta(minutes=1)
        elif interval == '5m':
            bar_start = dt.replace(second=0, microsecond=0, minute=(dt.minute // 5) * 5)
            bar_end = bar_start + datetime.timedelta(minutes=5)
        elif interval == '15m':
            bar_start = dt.replace(second=0, microsecond=0, minute=(dt.minute // 15) * 15)
            bar_end = bar_start + datetime.timedelta(minutes=15)
        else:
            bar_start = dt
            bar_end = dt

        return bar_start.strftime("%Y-%m-%d %H:%M:%S"), bar_end.strftime("%Y-%m-%d %H:%M:%S")

    def _update_bars(self, quote: QuoteOnline):
        if quote.stock_code not in self.bars:
            self.bars[quote.stock_code] = {}

        for interval in self.bar_intervals:
            bar_start, bar_end = self._get_bar_time_range(quote.datetime, interval)

            instrument_id = xt_adapter.from_xt_instrument_id(quote.stock_code)
            exchange_id = xt_adapter.extract_exchange_id(instrument_id)

            if interval not in self.bars[quote.stock_code]:
                self.bars[quote.stock_code][interval] = Bar(instrument_id, exchange_id, interval, bar_start, bar_end)

            current_bar = self.bars[quote.stock_code][interval]

            # 检查是否需要创建新的K线
            if current_bar.bar_start != bar_start:
                if current_bar.tick_count > 0:
                    current_bar.is_complete = True
                    current_bar.print()

                current_bar = Bar(instrument_id, exchange_id, interval, bar_start, bar_end)
                self.bars[quote.stock_code][interval] = current_bar

            current_bar.update(quote)

    def _check_and_log_bar_completion(self, bar_end: str, interval: str):
        """检查并记录当某个时间点的所有标的K线都完成时打印日志"""
        if interval not in self.completed_bar_times:
            self.completed_bar_times[interval] = set()

        # 如果这个时间点已经记录过，跳过
        if bar_end in self.completed_bar_times[interval]:
            return

        # 检查是否所有股票的这个时间点的K线都已完成
        all_completed = True
        for stock_code in self.stock_codes:
            if (stock_code in self.bars and
                interval in self.bars[stock_code] and
                self.bars[stock_code][interval].bar_end == bar_end and
                self.bars[stock_code][interval].tick_count > 0):
                continue
            else:
                all_completed = False
                break

        if all_completed and len(self.stock_codes) > 0:
            self.completed_bar_times[interval].add(bar_end)
            app_logger.info(f"所有标的 {interval} K线已完成，时间点: {bar_end}")

    def on_data(self, datas):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        if now <= "09:30:00" or now > "15:00:00":
            app_logger.info(f"非交易时段, [09:30:00 ~ 15:00:00]")
            return

        # trader = Trader.get_instance()
        # if not trader.connected or not trader.registed:
        #     app_logger.error("尚未连接到QMT或回调注册尚未完成")

        # 更新股票代码集合
        current_stock_codes = set(datas.keys())
        self.stock_codes.update(current_stock_codes)

        for stock_code in datas:
            data = datas.get(stock_code)
            quote = QuoteOnline.load_from_dict(stock_code, data)
            self.context.quotes_onine[stock_code] = quote

            # 更新K线数据
            self._update_bars(quote)

            # 执行策略
            # strategy.action(quote)

        # 检查是否有K线完成
        self._check_bar_completions()

    def _check_bar_completions(self):
        """检查所有股票的K线完成情况"""
        for interval in self.bar_intervals:
            # 收集所有股票的当前bar_end时间
            bar_end_times = set()
            for stock_code in self.stock_codes:
                if (stock_code in self.bars and
                    interval in self.bars[stock_code] and
                    self.bars[stock_code][interval].tick_count > 0):
                    bar_end = self.bars[stock_code][interval].bar_end
                    bar_end_times.add(bar_end)

            # 对每个时间点检查是否所有股票都完成了
            for bar_end in bar_end_times:
                self._check_and_log_bar_completion(bar_end, interval)

    def start(self):
        stock_codes = self.context.get_candidate_stock_codes()
        if len(stock_codes) > 0:
            # 初始化股票代码集合
            self.stock_codes = set(stock_codes)
            xtdata.subscribe_whole_quote(stock_codes, callback=self.on_data)
        else:
            app_logger.warning(f"未能在csv文件中找到候选标的")

    @classmethod
    def get_instance(cls) -> "Quote":
        if cls._instance is not None:
            return cls._instance

        with cls.lock:
            if not cls._instance:
                cls._instance = Quote()
            return cls._instance
