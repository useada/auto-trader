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


class ConvertibleBondStrategy(BaseStrategy):
    """
    可转债涨停策略

    当正股涨停时买入对应可转债，当正股打开涨停时卖出可转债
    """

    @property
    def name(self) -> str:
        return "convertible_bond"

    def get_subscribe_codes(self) -> List[str]:
        """获取可转债策略需要订阅的代码（正股+可转债）"""
        codes = []
        for stock_code, bond_info in self.context.stock_to_bond_map.items():
            codes.append(stock_code)  # 正股
            codes.append(bond_info["可转债代码"])  # 可转债
        return codes

    def should_handle(self, quote: QuoteOnline) -> bool:
        """
        判断是否应该处理该行情
        只处理配置中的正股行情
        """
        stock_code = quote.stock_code
        # 只处理正股行情
        return self.context.is_stock_code(stock_code)

    def on_quote(self, quote: QuoteOnline) -> None:
        """处理正股行情，判断是否触发可转债交易"""
        stock_code = quote.stock_code

        # 获取对应的可转债信息
        bond_info = self.context.get_bond_info_by_stock(stock_code)
        if bond_info is None:
            return

        bond_code = bond_info["可转债代码"]

        # 获取可转债当前行情
        bond_quote = self.context.quotes_onine.get(bond_code)
        if bond_quote is None:
            self.log_warning(f"未获取到可转债 {bond_code} 的行情")
            return

        # 判断正股是否涨停
        rise_limit = utils.get_rise_limit_by_stock_code(stock_code)
        is_limit_up = (
            round(quote.price, 2) >= round(quote.last_close * (1 + rise_limit), 2)
            and quote.ask_vol1 == 0
        )

        # 判断正股是否打开涨停
        is_limit_open = (
            round(quote.price, 2) >= round(quote.last_close * (1 + rise_limit), 2)
            and quote.ask_vol1 > 0
        )

        # 获取可转债持仓状态
        position = self.context.get_bond_position(bond_code)

        if is_limit_up and position is None:
            # 正股涨停且未持有可转债 -> 买入可转债
            self._buy_bond(bond_info, bond_quote)
        elif is_limit_open and position is not None:
            # 正股打开涨停且持有可转债 -> 卖出可转债
            self._sell_bond(bond_info, bond_quote, position)

    def _buy_bond(self, bond_info: dict, bond_quote: QuoteOnline) -> None:
        """买入可转债"""
        try:
            bond_code = bond_info["可转债代码"]
            bond_name = bond_info["可转债名称"]
            stock_code = bond_info["正股代码"]

            # 优先使用CSV中的买入金额，否则使用配置文件中的默认值
            buy_amount = float(
                bond_info.get("买入金额", self.config.convertible_bond_default_buy_amount)
            )

            # 检查是否已经下过单
            if self.context.is_already_buy(bond_code):
                return

            # 使用ask1价格买入（卖一价快速成交）
            price = bond_quote.ask1
            if price <= 0:
                price = bond_quote.price

            if price <= 0:
                self.log_warning(f"可转债 {bond_code} 价格异常: {price}")
                return

            # 计算买入数量（可转债最小单位是10张）
            min_size = self.config.convertible_bond_min_buy_size
            size = int(buy_amount / price / 10) * 10
            if size < min_size:
                size = min_size

            # 检查账户余额
            account_info = self.trader.query_asset()
            if account_info is None:
                self.log_error("无法获取账户信息")
                return

            total_cost = price * size
            if account_info.cash < total_cost:
                self.log_error(
                    f"终止买入可转债 {bond_code}, 账户余额不足, "
                    f"需要资金: {total_cost}, 剩余资金: {account_info.cash}"
                )
                return

            # 执行买入
            order_id = self.trader.buy(
                bond_code,
                size,
                price,
                11,  # 限价
                "可转债涨停",
                f"正股{stock_code}涨停买入"
            )

            if order_id != -1:
                message = (
                    f"可转债 {bond_name}({bond_code}) 下单成功，"
                    f"委托价: {price:.3f}, 委托量: {size}张, 成本: {total_cost:.2f}"
                )
                print(chalk.yellow(message))
                self.log_info(message)

                # 记录临时买入状态
                self.context.set_already_buy(bond_code)

                # 记录持仓
                self.context.set_bond_position(bond_code, size, price)
            else:
                self.log_error(f"可转债 {bond_code} 下单失败，QMT返回的委托单号是-1")

        except Exception as err:
            traceback.print_exc()
            self.log_error(str(err))

    def _sell_bond(self, bond_info: dict, bond_quote: QuoteOnline, position: dict) -> None:
        """卖出可转债"""
        try:
            bond_code = bond_info["可转债代码"]
            bond_name = bond_info["可转债名称"]
            stock_code = bond_info["正股代码"]

            # 检查是否已经下过卖单
            if self.context.is_already_sell(bond_code):
                return

            # 使用bid1价格卖出（买一价快速成交）
            price = bond_quote.bid1
            if price <= 0:
                price = bond_quote.price

            if price <= 0:
                self.log_warning(f"可转债 {bond_code} 卖出价格异常: {price}")
                return

            # 获取持仓数量
            volume = position["volume"]
            buy_price = position["price"]

            # 执行卖出
            order = self.trader.sell(
                bond_code,
                volume,
                price,
                11,  # 限价
                "可转债涨停",
                f"正股{stock_code}打开涨停卖出"
            )

            if order.get("order_id", -1) != -1:
                profit = (price - buy_price) * volume
                profit_rate = (price - buy_price) / buy_price * 100

                message = (
                    f"可转债 {bond_name}({bond_code}) 卖出下单成功，"
                    f"委托价: {price:.3f}, 委托量: {volume}张, "
                    f"买入价: {buy_price:.3f}, 盈亏: {profit:.2f}元 ({profit_rate:.2f}%)"
                )
                print(chalk.green(message))
                self.log_info(message)

                # 记录临时卖出状态
                self.context.set_already_sell(bond_code)

                # 清除持仓记录
                self.context.clear_bond_position(bond_code)
            else:
                self.log_error(f"可转债 {bond_code} 卖出下单失败")

        except Exception as err:
            traceback.print_exc()
            self.log_error(str(err))
