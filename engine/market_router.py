#!/usr/bin/env python3
"""Market Router - Unified HK/US market detection and strategy selection."""

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, time
from enum import Enum
from zoneinfo import ZoneInfo
from typing import Optional

HK_TZ = ZoneInfo("Asia/Hong_Kong")


class Market(Enum):
    HK = "hk"
    US = "us"
    CLOSED = "closed"
    PRE_MARKET = "pre_market"
    AFTER_HOURS = "after_hours"


@dataclass
class MarketHours:
    name: str
    open_hkt: tuple[int, int]
    close_hkt: tuple[int, int]
    pre_market_hkt: tuple[int, int] | None = None
    after_hours_hkt: tuple[int, int] | None = None


HK_HOURS = MarketHours(
    name="HK",
    open_hkt=(9, 30),
    close_hkt=(16, 0),
    pre_market_hkt=(9, 0),
    after_hours_hkt=(16, 1),
)

US_HOURS = MarketHours(
    name="US",
    open_hkt=(21, 30),
    close_hkt=(4, 0),
    pre_market_hkt=(21, 0),
    after_hours_hkt=(4, 1),
)


def hkt_now() -> tuple[int, int]:
    now = datetime.now(HK_TZ)
    return (now.hour, now.minute)


def hkt_to_int(h: int, m: int) -> int:
    return h * 100 + m


def is_in_range(current: int, start: int, end: int, wrap: bool = False) -> bool:
    if wrap:
        if start <= end:
            return start <= current <= end
        else:
            return current >= start or current <= end
    else:
        return start <= current <= end


def detect_market() -> Market:
    now_hkt = hkt_now()
    current = hkt_to_int(now_hkt[0], now_hkt[1])
    weekday = datetime.now(HK_TZ).weekday()
    
    if weekday >= 5:
        return Market.CLOSED
    
    hk_open = hkt_to_int(*HK_HOURS.open_hkt)
    hk_close = hkt_to_int(*HK_HOURS.close_hkt)
    
    if is_in_range(current, hk_open, hk_close):
        return Market.HK
    
    us_open = hkt_to_int(*US_HOURS.open_hkt)
    us_close = hkt_to_int(*US_HOURS.close_hkt)
    
    if is_in_range(current, us_open, us_close, wrap=True):
        return Market.US
    
    return Market.CLOSED


def get_market_info() -> dict:
    market = detect_market()
    now = datetime.now(HK_TZ)
    weekday = now.strftime("%A")
    
    return {
        "market": market.value,
        "timestamp_hkt": now.isoformat(),
        "weekday": weekday,
        "is_weekend": weekday in ["Saturday", "Sunday"],
        "hk_enabled": market == Market.HK,
        "us_enabled": market == Market.US,
        "can_trade": market in (Market.HK, Market.US),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(get_market_info(), indent=2, ensure_ascii=False))
