#!/usr/bin/env python3
"""Unified Kiro Quant Launcher - Auto-detects HK/US market and runs appropriate strategy."""

import asyncio
import json
import os
import sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

# Load .env manually
PROJECT_ROOT = Path(__file__).parent
_env_path = PROJECT_ROOT / ".env"
if _env_path.exists():
    for _line in _env_path.read_text().splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip())

# Add engine to path
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "engine"))

from engine.market_router import detect_market, get_market_info, Market

HK_TZ = ZoneInfo("Asia/Hong_Kong")

# Market symbols configuration
MARKET_SYMBOLS = {
    Market.HK: [
        "0700.HK", "9988.HK", "3690.HK", "1024.HK", "2318.HK", 
        "1299.HK", "0941.HK", "0688.HK", "1109.HK", "1810.HK",
        "0005.HK", "0388.HK", "0960.HK", "0175.HK", "2688.HK", "2269.HK", "1211.HK", "2018.HK",
    ],
    Market.US: [
        "NVDA", "TSLA", "F", "AAPL", "MSFT", "GOOGL", "META", "AMZN", "AMD", "PLTR", "OKLO", "URA", "TSLL",
    ],
    Market.CLOSED: [],
}


def detect_and_log():
    """Detect current market and log the decision."""
    info = get_market_info()
    market_str = info["market"].upper()
    
    print("=" * 50)
    print(f"  Kiro Quant Unified Launcher")
    print("=" * 50)
    print(f"  Time (HKT): {info['timestamp_hkt']}")
    print(f"  Weekday: {info['weekday']}")
    print("-" * 50)
    print(f"  Current Market: {market_str}")
    print(f"  HK Session: {'🟢 ACTIVE' if info['hk_enabled'] else '⚪ inactive'}")
    print(f"  US Session: {'🟢 ACTIVE' if info['us_enabled'] else '⚪ inactive'}")
    print(f"  Can Trade: {'✅ YES' if info['can_trade'] else '❌ NO'}")
    print("=" * 50)
    
    return info


def get_trading_config(market: Market) -> dict:
    """Get trading configuration for the detected market."""
    symbols = MARKET_SYMBOLS.get(market, [])
    
    config = {
        "market": market.value,
        "symbols": symbols,
        "symbol_count": len(symbols),
        "trading_enabled": market in (Market.HK, Market.US),
    }
    
    if market == Market.HK:
        config["market_name"] = "🇭🇰 Hong Kong"
        config["trading_hours"] = "09:30 - 16:00 HKT"
    elif market == Market.US:
        config["market_name"] = "🇺🇸 United States"
        config["trading_hours"] = "21:30 - 04:00 HKT"
    else:
        config["market_name"] = "⭕ Markets Closed"
        config["trading_hours"] = "No trading session"
    
    return config


async def run_trading_loop(market: Market, symbols: list):
    """Run the V3 trading loop for the detected market."""
    print(f"\n🚀 Starting {market.value.upper()} trading with {len(symbols)} symbols...")
    
    try:
        # Import V3 engine components
        from engine.core.futu_connector import FutuConnector
        from engine.core.main_loop import LiveConfig, LiveTradingLoop
        from engine.models.brain import KiroLSTM
        from engine.models.manager import DataPreparer, ModelManager
        from engine.risk.manager import RiskController
        
        # Build LiveConfig
        live_config = LiveConfig(
            symbols_list=symbols,
            polling_seconds=60,
            prediction_threshold=0.01,
            auto_trade=True,
            paper_trading=True,
            buy_cooldown_cycles=3,
        )
        
        # Initialize components
        connector = FutuConnector(
            host=os.getenv("FUTU_OPEND_HOST", "192.168.128.135"),
            port=int(os.getenv("FUTU_OPEND_PORT", "11113")),
        )
        
        risk_ctrl = RiskController()
        
        loop = LiveTradingLoop(
            config=live_config,
            futu_connector=connector,
            risk_controller=risk_ctrl,
        )
        
        print("✅ V3 Trading Engine initialized")
        print(f"   Market: {market.value.upper()}")
        print(f"   Symbols: {len(symbols)}")
        print(f"   Paper Trading: {live_config.paper_trading}")
        
        # Run the loop
        await loop.run()
        
    except Exception as e:
        print(f"❌ Trading loop error: {e}")
        raise


def main():
    """Main entry point."""
    info = detect_and_log()
    market = Market(info["market"])
    config = get_trading_config(market)
    
    print(f"\n📊 Trading Config:")
    print(f"   Market: {config.get('market_name', config['market'])}")
    print(f"   Hours: {config.get('trading_hours', 'N/A')}")
    print(f"   Symbols: {config['symbol_count']}")
    
    if not config["trading_enabled"]:
        print("\n⏸️  Markets closed. No trading will occur.")
        print("   The launcher will exit. Cron job will retry when markets open.")
        return 0
    
    # Print symbols
    print(f"\n📋 Active Symbols:")
    for i, sym in enumerate(config["symbols"][:10], 1):
        print(f"   {i:2d}. {sym}")
    if len(config["symbols"]) > 10:
        print(f"   ... and {len(config['symbols']) - 10} more")
    
    print("\n" + "=" * 50)
    print("✅ Unified Launcher configured successfully!")
    print("=" * 50)
    
    # For now, just print config (actual trading loop would be started here)
    # In production, you would call: asyncio.run(run_trading_loop(market, config["symbols"]))
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
