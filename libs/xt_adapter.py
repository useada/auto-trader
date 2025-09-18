"""
交易所常量定义及转换工具
"""
import enum
from enum import Enum
from typing import Dict, Optional

# EXCHANGES = ["CFFEX", "SHFE", "DCE", "CZCE", "INE", "USER"]
class ExchangeID(Enum):
    """交易所枚举"""
    SHSE = "SHSE"
    SZSE = "SZSE"

# 交易所ID 到迅投 映射
EXCHANGE_ID_HULU_TO_XT_MAP = {
    ExchangeID.SHSE: "SH",
    ExchangeID.SZSE: "SZ",
}

# 交易所ID 迅投到HULU 映射
EXCHANGE_XT_TO_HULU_MAP = {v: k for k, v in EXCHANGE_ID_HULU_TO_XT_MAP.items()}


# 转迅投交易所ID
def to_xt_exchange_id(exchange_id: ExchangeID) -> str:
    """将系统交易所ID转换为迅投交易所ID"""
    return EXCHANGE_ID_HULU_TO_XT_MAP.get(exchange_id)


# 从迅投交易所ID转系统交易所ID
def from_xt_exchange_id(xt_exchange_id: str) -> ExchangeID:
    """将迅投交易所ID转换为系统交易所ID"""
    return EXCHANGE_XT_TO_HULU_MAP.get(xt_exchange_id)


# 转迅投instrument_id，迅投instrument_id格式为：代码.交易所ID
# 系统instrument_id格式为 交易所ID.代码
def to_xt_instrument_id(instrument_id: str) -> str:
    """将系统instrument_id转换为迅投instrument_id"""
    if not instrument_id:
        return ""

    parts = instrument_id.split('.')
    if len(parts) != 2:
        return instrument_id

    exchange_id, code = parts
    xt_exchange_id = to_xt_exchange_id(ExchangeID(exchange_id))

    if xt_exchange_id:
        return f"{code}.{xt_exchange_id}"
    return instrument_id


def from_xt_instrument_id(xt_instrument_id: str) -> str:
    """将迅投instrument_id转换为系统instrument_id"""
    if not xt_instrument_id:
        return ""

    parts = xt_instrument_id.split('.')
    if len(parts) != 2:
        return xt_instrument_id

    code, xt_exchange_id = parts
    exchange_id = from_xt_exchange_id(xt_exchange_id)

    if exchange_id:
        return f"{exchange_id.value}.{code}"
    return xt_instrument_id


# 从instrument_id提取交易所ID
def extract_exchange_id(instrument_id: str) -> ExchangeID:
    """从instrument_id中提取交易所ID"""
    if not instrument_id:
        return None

    parts = instrument_id.split('.')
    if len(parts) != 2:
        return None

    exchange_id = parts[0]
    try:
        return ExchangeID(exchange_id)
    except ValueError:
        return None

# 从instrument_id提取交易所ID
def extract_xt_exchange_id(xt_instrument_id: str) -> str:
    """从instrument_id中提取交易所ID"""
    if not xt_instrument_id:
        return ""

    parts = xt_instrument_id.split('.')
    if len(parts) != 2:
        return ""

    xt_exchange_id = parts[1]
    return xt_exchange_id
