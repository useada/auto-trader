"""
Created by 满仓干 on - 2025/03/10.
"""

"""
免责声明:
本程序仅供学习交流使用，在实盘使用本程序造成的投资上(不仅限于)的任何损失与程序作者无任何关系, 同意才能使用
运行本程序即同意上述免责声明
"""

import traceback
from typing import List

from simple_chalk import chalk

from strategies.base import BaseStrategy
from libs.models import QuoteOnline
import libs.utils as utils


class BoardStrategy(BaseStrategy):
    """
    打板策略

    当股票涨停（价格达到涨停价且卖一无量）时，执行买入操作
    """

    @property
    def name(self) -> str:
        return "board"

    def get_subscribe_codes(self) -> List[str]:
        """获取打板策略需要订阅的股票代码"""
        return self.context.get_candidate_stock_codes()

    def should_handle(self, quote: QuoteOnline) -> bool:
        """
        判断是否应该处理该行情
        排除可转债策略已处理的正股和可转债
        """
        stock_code = quote.stock_code
        # 排除正股（可转债策略处理）
        if self.context.is_stock_code(stock_code):
            return False
        # 排除可转债
        if self.context.is_bond_code(stock_code):
            return False
        return True

    def on_quote(self, quote: QuoteOnline) -> None:
        """处理行情，执行打板逻辑"""
        self._buy(quote)

    def _buy(self, quote: QuoteOnline) -> None:
        """执行买入逻辑"""
        try:
            stock_code = quote.stock_code
            price = quote.price
            last_close = quote.last_close

            # 检查是否已经下过单
            if self.context.is_already_buy(stock_code):
                return

            # 从csv文件里面取配置的信息
            detailed_info = self.context.get_stock_detail_info(stock_code)
            if detailed_info is None:
                print(chalk.red(f"{stock_code} 无法在csv文件中获取标的信息"))
                return

            # 判断是否涨停
            rise_limit = utils.get_rise_limit_by_stock_code(stock_code)
            is_limit_up = (
                round(price, 2) >= round(last_close * (1 + rise_limit), 2)
                and quote.ask_vol1 == 0
            )

            if not is_limit_up:
                return

            ######################################################################
            #      定制条件从这里开始 - 你的策略逻辑应该都写在这里                      #
            ######################################################################

            # 1. 5日涨幅限制
            max_5day_rise = self.config.board_max_5day_rise
            if detailed_info.get("5涨", 0) > max_5day_rise:
                self.log_info(f"{stock_code} 5日涨幅大于{max_5day_rise}%, 终止打板")
                return

            # 2. 封单金额限制
            min_seal_amount = self.config.board_min_seal_amount
            if quote.bid1 * quote.bid_vol1 < min_seal_amount:
                self.log_info(f"{stock_code} 封单金额小于{min_seal_amount/10000:.0f}万，终止打板")
                return

            # 3. 其他自定义条件可以在这里添加

            ############################ 定制条件结束 ###########################

            # 检查账户余额
            account_info = self.trader.query_asset()
            if account_info is None:
                self.log_error("无法获取账户信息")
                return

            # 获取买入数量
            size = self.config.board_default_buy_size

            # 检查资金是否充足
            if account_info.cash < price * size:
                self.log_error(
                    f"终止买入{stock_code}, 账户余额不足, "
                    f"需要资金: {price * size}, 剩余资金: {account_info.cash}"
                )
                account_info.print()
                return

            # 执行买入操作
            order_id = self.trader.buy(
                stock_code,
                size,
                price,
                11,  # 限价
                "打板",
                detailed_info.get("备注", "")
            )

            if order_id != -1:
                message = f"{stock_code} 下单成功，委托价: {price:.2f}, 委托量: {size}, 成本: {price * size}"
                print(chalk.yellow(message))
                self.context.set_already_buy(stock_code)
            else:
                self.log_error(f"{stock_code} 下单失败，QMT返回的委托单号是-1")

        except Exception as err:
            traceback.print_exc()
            self.log_error(str(err))
