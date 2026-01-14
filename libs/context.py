"""
Created by 满仓干 on - 2025/03/10.
"""

"""
免责声明: 
本程序仅供学习交流使用，在实盘使用本程序造成的投资上(不仅限于)的任何损失与程序作者无任何关系, 同意才能使用
运行本程序即同意上述免责声明 
"""

import datetime
import os
import threading
from typing import Dict, List, Optional
import pandas as pd
from simple_chalk import chalk
from terminaltables3 import AsciiTable

from libs.config_loader import get_config
from libs.models import Order, QuoteOnline, TemporaryOrder, Trade


class Context:
    _instance: Optional["Context"] = None
    lock = threading.Lock()

    def __init__(self):
        self._config = get_config()

        # 从配置文件读取CSV路径
        board_csv = self._config.board_csv_file
        if os.path.exists(board_csv):
            self.candidate_stocks = pd.read_csv(board_csv)
        else:
            self.candidate_stocks = pd.DataFrame(columns=["证券代码"])

        self.orders: List[Order] = []
        self.trades: List[Trade] = []
        self.temp_buy_orders: List[TemporaryOrder] = []
        self.temp_sell_orders: List[TemporaryOrder] = []
        self.quotes_onine = {}

        # 策略订阅的代码（由各策略注册）
        self._subscribe_codes: Dict[str, List[str]] = {}  # 策略名 -> 订阅代码列表

        # 可转债相关数据结构
        self.stock_to_bond_map: Dict[str, dict] = {}  # 正股代码 -> 可转债信息
        self.bond_to_stock_map: Dict[str, str] = {}   # 可转债代码 -> 正股代码
        self.bond_positions: Dict[str, dict] = {}     # 可转债持仓追踪
        self._load_convertible_bonds()

    def _load_convertible_bonds(self) -> None:
        """加载可转债配置并构建映射关系"""
        csv_path = self._config.convertible_bond_csv_file
        if not os.path.exists(csv_path):
            return

        self.convertible_bonds = pd.read_csv(csv_path)
        for _, row in self.convertible_bonds.iterrows():
            stock_code = row["正股代码"]
            bond_code = row["可转债代码"]
            bond_info = row.to_dict()
            self.stock_to_bond_map[stock_code] = bond_info
            self.bond_to_stock_map[bond_code] = stock_code

    def get_candidate_stock_codes(self) -> List[str]:
        return self.candidate_stocks["证券代码"].to_list()

    def get_stock_detail_info(self, stock_code: str) -> Optional[dict]:
        d = self.candidate_stocks[
            (self.candidate_stocks["证券代码"] == stock_code)
        ].to_dict(orient="records")
        if len(d) > 0:
            return d[0]
        return None

    def print_orders(self) -> None:
        table_data = []
        table_data.append(
            [
                "账户",
                "证券代码",
                "委托单类型",
                "委托价",
                "委托量",
                "报价方式",
                "成交价",
                "成交量",
                "状态",
                "下单时间",
            ]
        )
        for order in self.orders:
            table_data.append(
                [
                    order.account_id,
                    order.stock_code,
                    (
                        chalk.red(order.order_type_name)
                        if order.order_type_name == "股票买入"
                        else (
                            chalk.green(order.order_type_name)
                            if order.order_type_name == "股票卖出"
                            else chalk.blue(order.order_type_name)
                        )
                    ),
                    order.price,
                    order.order_volume,
                    order.price_type_name,
                    order.traded_price,
                    order.traded_volume,
                    order.order_status_name,
                    datetime.datetime.fromtimestamp(order.order_time).strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                ]
            )
        table = AsciiTable(table_data)
        table.title = "委托列表"
        print(table.table)

    def print_candidate_stocks(self) -> None:
        table_data = []
        columns = self.candidate_stocks.columns.to_list()
        columns.append("当前涨幅")
        table_data.append(columns)
        for _, item in self.candidate_stocks.iterrows():
            values = []
            for c in columns:
                if c != "当前涨幅":
                    values.append(item.get(c))

            stock_code = item.get("证券代码")
            quote: Optional[QuoteOnline] = self.quotes_onine.get(stock_code, None)
            if quote != None:
                rise = (quote.price - quote.last_close) * 100 / quote.last_close
                rise_text = f"{round(rise, 2)}%"
                values.append(
                    chalk.red(rise_text)
                    if rise > 0
                    else (chalk.green(rise_text) if rise < 0 else rise_text)
                )
            else:
                values.append("-")

            table_data.append(values)

        table = AsciiTable(table_data)
        table.title = "候选列表"
        print(table.table)

    def print_trades(self) -> None:
        table_data = []
        table_data.append(
            [
                "账户",
                "证券代码",
                "委托单类型",
                "成交价",
                "成交量",
                "成交时间",
            ]
        )

        for trade in self.trades:
            table_data.append(
                [
                    trade.account_id,
                    trade.stock_code,
                    (
                        chalk.red(trade.order_type_name)
                        if trade.order_type_name == "股票买入"
                        else (
                            chalk.green(trade.order_type_name)
                            if trade.order_type_name == "股票卖出"
                            else chalk.blue(trade.order_type_name)
                        )
                    ),
                    trade.traded_price,
                    trade.traded_volume,
                    datetime.datetime.fromtimestamp(trade.traded_time).strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                ]
            )
        table = AsciiTable(table_data)
        table.title = "成交列表"
        print(table.table)

    def register_subscribe_codes(self, strategy_name: str, codes: List[str]) -> None:
        """
        注册策略的订阅代码

        Args:
            strategy_name: 策略名称
            codes: 需要订阅的代码列表
        """
        self._subscribe_codes[strategy_name] = codes

    def get_all_subscribe_codes(self) -> List[str]:
        """获取所有策略注册的订阅代码（去重）"""
        codes = set()
        for strategy_codes in self._subscribe_codes.values():
            codes.update(strategy_codes)
        return list(codes)

    def get_bond_info_by_stock(self, stock_code: str) -> Optional[dict]:
        """根据正股代码获取可转债信息"""
        return self.stock_to_bond_map.get(stock_code)

    def get_stock_code_by_bond(self, bond_code: str) -> Optional[str]:
        """根据可转债代码获取正股代码"""
        return self.bond_to_stock_map.get(bond_code)

    def is_stock_code(self, code: str) -> bool:
        """判断是否为正股代码（在可转债配置中）"""
        return code in self.stock_to_bond_map

    def is_bond_code(self, code: str) -> bool:
        """判断是否为可转债代码"""
        return code in self.bond_to_stock_map

    def set_bond_position(self, bond_code: str, volume: int, price: float) -> None:
        """记录可转债持仓"""
        self.bond_positions[bond_code] = {
            "bond_code": bond_code,
            "volume": volume,
            "price": price,
            "buy_time": datetime.datetime.now()
        }

    def get_bond_position(self, bond_code: str) -> Optional[dict]:
        """获取可转债持仓"""
        return self.bond_positions.get(bond_code)

    def clear_bond_position(self, bond_code: str) -> None:
        """清除可转债持仓记录"""
        if bond_code in self.bond_positions:
            del self.bond_positions[bond_code]

    def is_already_sell(self, stock_code: str) -> bool:
        """判断是否已经下过卖单"""
        # 检查委托列表
        flag = len(list(filter(
            lambda x: x.stock_code == stock_code and x.order_type_name == "股票卖出",
            self.orders
        ))) > 0

        # 检查临时卖出订单
        if not flag:
            # 过滤超过1分钟的临时订单
            self.temp_sell_orders = list(filter(
                lambda x: (datetime.datetime.now() - x.order_time) < datetime.timedelta(minutes=1),
                self.temp_sell_orders
            ))
            flag = len(list(filter(
                lambda x: x.stock_code == stock_code,
                self.temp_sell_orders
            ))) > 0

        return flag

    def set_already_sell(self, stock_code: str) -> None:
        """标记已下卖单"""
        self.temp_sell_orders.append(TemporaryOrder(stock_code))

    def is_already_buy(self, stock_code: str) -> bool:
        """
        判断是不是已经下过单
        1. 从委托列表看是不是存在该标的”股票买入“委托，这里不管状态，换句话说：假如你手动撤单了，程序也不再下单了
        2. 因为每隔3秒就会收到行情数据，假如：QMT回调速度慢的话，可能会导致重复下单，所以在context对象里面增加了一个临时委托单的概念，用于应对这种情况，数据保存1分钟
        """
        # 先看一下，委托列表里面有没有
        flag = (
            len(
                list(
                    filter(
                        lambda x: x.stock_code == stock_code
                        and x.order_type_name == "股票买入",
                        self.orders,
                    )
                )
            )
            > 0
        )

        # 再看一下临时委托单里面有没有
        if not flag:
            # 先把超过一分钟的数据过滤掉
            self.temp_buy_orders = list(
                filter(
                    lambda x: x.stock_code == stock_code
                    and (
                        (datetime.datetime.now() - x.order_time)
                        > datetime.timedelta(minutes=1)
                    ),
                    self.temp_buy_orders,
                )
            )
            # 再看有没有
            flag = (
                len(
                    list(
                        filter(
                            lambda x: x.stock_code == stock_code, self.temp_buy_orders
                        )
                    )
                )
                > 0
            )

        return flag

    def set_already_buy(self, stock_code: str) -> None:
        self.temp_buy_orders.append(TemporaryOrder(stock_code))

    @classmethod
    def get_instance(cls) -> "Context":
        if cls._instance != None:
            return cls._instance

        with cls.lock:
            if not cls._instance:
                cls._instance = Context()
            return cls._instance
