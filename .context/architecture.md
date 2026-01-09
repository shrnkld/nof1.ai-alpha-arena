# Architecture

## High-level overview
The repo is a local-first AI trading bot with a desktop UI (NiceGUI) and a backend engine that:

1. Collects market + account context
2. Asks an LLM for trade decisions
3. Either executes trades automatically or queues proposals for manual approval
4. Persists activity (logs/diary and optionally database)

The system is designed to support multiple trading backends (CEX/perps and DEX/spot) through a unified interface.

## Main runtime components

### 1) UI (NiceGUI desktop app)
- Entry point: `main.py`
- UI app factory: `src/gui/app.py`
- Runs as a desktop window via `ui.run(native=True)` (pywebview)

Responsibilities:
- Display dashboard, market data, positions, open orders, fills, reasoning
- Start/stop the bot
- Manual mode: show pending trade proposals and allow approve/reject

### 2) Bot engine (core orchestration)
- `src/backend/bot_engine.py` (`TradingBotEngine`)

Responsibilities:
- Periodic loop:
  - Fetch account state from trading backend
  - Fetch market data + indicators
  - Build prompt/context payload
  - Request decisions from the LLM agent
  - Execute trades or create proposals
- Emits updates to the UI via callbacks (`on_state_update`, `on_trade_executed`, `on_error`)

### 3) LLM decision maker
- `src/backend/agent/decision_maker.py` (`TradingAgent`)

Responsibilities:
- Turn the bot’s context payload into structured trade decisions
- Uses configured LLM provider (e.g. OpenRouter / OpenAI-compatible API)

### 4) Indicators / market data
- `src/backend/indicators/taapi_client.py` (`TAAPIClient`)
- `src/backend/indicators/taapi_cache.py`

Responsibilities:
- Fetch technical indicators (bulk requests, caching)
- Respect rate limits (engine sleeps between assets)

### 5) Trading backend plugin layer
- Interface: `src/backend/trading/base_trading_api.py` (`BaseTradingAPI`)
- Factory: `src/backend/trading/factory.py` (`TradingBackendFactory`)
- Implementations:
  - Hyperliquid perps: `src/backend/trading/hyperliquid_api.py`
  - Solana spot swaps via Jupiter: `src/backend/trading/solana_dex_api.py`

Responsibilities:
- Provide a consistent async interface for:
  - market buy/sell
  - TP/SL (may be unsupported on some backends)
  - account state, pricing, orders, fills

### 6) Persistence
Current persistence mechanisms:
- JSONL diary: `data/diary.jsonl` (written by `TradingBotEngine`)
- Prompt log: `data/prompts.log`
- Optional database layer (SQLAlchemy):
  - `src/database/models.py`
  - `src/database/db_manager.py`

## Data flow (typical loop)
1. UI starts bot → `TradingBotEngine.start()`
2. Bot loop fetches account state: `trading_api.get_user_state()`
3. Bot fetches per-asset price + indicators
4. Bot builds JSON context and calls LLM agent
5. Agent returns `trade_decisions` (+ reasoning)
6. Bot either:
   - Auto mode: calls `trading_api.place_buy_order/place_sell_order`, then TP/SL if applicable
   - Manual mode: creates `TradeProposal` objects (no execution) → UI can approve later
7. Bot updates UI state via callback

## Backend differences (important)
- Hyperliquid:
  - Positions, open orders, fills are meaningful.
  - Funding/open interest may be available.
  - TP/SL are supported via trigger orders.

- Solana (Jupiter swaps):
  - No perps positions concept; account state is token balances.
  - No “open orders” for market swaps.
  - TP/SL are not natively supported (would require an external monitoring service).

## Known architecture gaps / tech debt
See `/.context/status.md` for current known issues. The most important architectural bug is that `TradingBotEngine` still has leftover `self.hyperliquid` references in a couple of paths, which breaks the backend abstraction.
