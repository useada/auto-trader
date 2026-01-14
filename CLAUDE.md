# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.
# Always communicate in Chinese.

## Project Overview

This is an automated stock trading system for Mini QMT (迅投量化交易平台). It monitors real-time stock prices and places buy orders when stocks hit the daily limit (涨停板打板策略).

**Platform**: Windows only (requires Mini QMT client running)
**Language**: Chinese (中文)

## Running the Application

```bash
# Run the main application (Windows)
python app.py
```

Before running:
1. Mini QMT must be running with "独立交易" (independent trading) mode enabled
2. Configure `config.py` with your QMT installation path and account ID
3. Populate `stocks.csv` with candidate stocks (required column: `证券代码`)

Runtime commands:
- Press `P` to print candidate stocks, orders, and trades

## Dependencies

Install via pip:
```bash
pip install pandas terminaltables3 simple_chalk colorama apscheduler pytz
```

Additionally requires `xtquant` SDK manually installed from QMT (copy to Python's site-packages).

## Architecture

### Entry Point
- `app.py` - Starts Trader, Quote, and BackendJob services in sequence

### Core Components (all singletons using `get_instance()`)

- **Trader** (`libs/trader.py`) - Connects to QMT via XtQuantTrader API, handles order placement and callbacks. Auto-reconnects on disconnection.

- **Quote** (`libs/quote.py`) - Subscribes to real-time quotes via `xtdata.subscribe_whole_quote()`. Triggers `strategy.action()` on each quote update.

- **Context** (`libs/context.py`) - Central state management. Holds candidate stocks (from CSV), orders, trades, and temporary buy locks. Prevents duplicate orders via `is_already_buy()`.

- **BackendJob** (`libs/backend_job.py`) - APScheduler-based background tasks. Auto-restarts app at 09:00 daily.

### Strategy Layer
- `strategy.py` - Contains `buy()` function where custom trading logic goes. The section between `定制条件从这里开始` and `定制条件结束` comments is the designated area for custom strategy rules.

### Data Models (`libs/models.py`)
- `QuoteOnline` - Real-time quote data (price, bid/ask, volume)
- `Order`, `Trade` - Order and trade records
- `AccountAsset` - Account balance information
- `TemporaryOrder` - Temporary lock to prevent duplicate orders (1-minute expiry)

### Utilities
- `libs/shared.py` - XtQuant object/constant decoders (order types, status codes, etc.)
- `libs/utils.py` - Quote display formatting and price limit calculation
- `libs/logger.py` - Multi-logger setup (app, account, trade, error) with colored console output

## Key Business Logic

### Price Limit Detection (`strategy.py:62-64`)
A stock is considered at daily limit when:
1. Current price >= last_close * (1 + rise_limit)
2. `ask_vol1 == 0` (no sell orders at ask1)

Rise limits: 10% for main boards (60xxxx, 00xxxx), 20% for ChiNext/STAR (30xxxx, 68xxxx)

### Order Deduplication (`libs/context.py:156-201`)
Orders are blocked if:
1. Stock already has a buy order in `orders` list, OR
2. Stock has a temporary lock (within 1 minute of last order attempt)

## Configuration

`config.py`:
- `QMT_PATH` - QMT installation userdata path
- `QMT_ACCOUNT_ID` - Trading account ID
- `QMT_ACCOUNT_TYPE` - Always "STOCK"

`stocks.csv`:
- Required column: `证券代码` (stock code, e.g., `603918.SH`)
- Optional columns can be referenced in strategy via `detailed_info.get("column_name")`

## Logs

Logs are written to `logs/<script_name>/`:
- `app.log` - General application logs
- `account.log` - Account status events
- `trade.log` - Order and trade events
- `error.log` - Error logs
