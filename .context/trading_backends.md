# Trading backends

## Goal
Provide a single, backend-agnostic interface so the bot engine and UI do not care whether execution is happening on:
- Hyperliquid perps (CEX-like)
- Solana DEX spot swaps (Jupiter)
- Future: EVM DEXs (Base, Arbitrum, Ethereum)

## Key files
- Interface: `src/backend/trading/base_trading_api.py`
- Types: `src/backend/trading/types.py` (notably `OrderResult`)
- Factory: `src/backend/trading/factory.py`
- Hyperliquid: `src/backend/trading/hyperliquid_api.py`
- Solana: `src/backend/trading/solana_dex_api.py`

## Backend selection
Backend selection is done via:
- env/config: `TRADING_BACKEND`
- loader: `src/backend/config_loader.py` populates `CONFIG["trading_backend"]`
- factory: `TradingBackendFactory.create_backend()`

Supported values (current):
- `hyperliquid`
- `solana`
- placeholders (not implemented): `ethereum`, `base`, `arbitrum`

## BaseTradingAPI contract
`BaseTradingAPI` defines async methods for:
- `place_buy_order(asset, amount, slippage=0.01, **kwargs) -> OrderResult`
- `place_sell_order(...) -> OrderResult`
- `place_take_profit(...) -> OrderResult`
- `place_stop_loss(...) -> OrderResult`
- `get_user_state() -> Dict`
- `get_current_price(asset) -> float`
- `get_open_orders() -> List[Dict]`
- `cancel_order(asset, order_id) -> bool`
- `cancel_all_orders(asset) -> Dict`
- `get_recent_fills(limit=50) -> List[Dict]`
- `round_size(asset, amount) -> float`

Optional methods with default `None`:
- `get_open_interest(asset)`
- `get_funding_rate(asset)`

## Capability differences (critical)
### Hyperliquid perps
- Has “positions”, “open orders”, “fills”.
- TP/SL supported via trigger orders.
- Funding/open interest may be supported.

### Solana DEX swaps (Jupiter)
- No perps positions; account state is balances.
- No open orders for immediate swaps.
- `get_recent_fills()` currently returns empty (not implemented).
- TP/SL are not natively supported; current implementation returns `OrderResult(success=False, error=...)`.

## Known tech debt
- `TradingBotEngine` should only use `self.trading_api`, but there are known leftover `self.hyperliquid` references (see `/.context/status.md`).

## Extending to new backends
To add a new backend (e.g. Base):
1. Create `src/backend/trading/<new_backend>_api.py` implementing `BaseTradingAPI`.
2. Add factory routing in `TradingBackendFactory.create_backend()`.
3. Update `.env.example`, `config_loader.py`, and `/.context/` docs.
4. Add unit tests validating factory selection and interface compliance.
