# Project Status

## Summary
This repo is a local-first AI trading bot with a NiceGUI desktop UI. It supports multiple trading backends via a factory + abstract interface:
- Hyperliquid (perps; existing)
- Solana DEX via Jupiter (spot; new)

## What’s implemented (as of 2026-01-08)

### `.context` memory bank
- `/.context/README.md`: how the memory bank works.
- `/.context/status.md`: current state + known issues.
- `/.context/architecture.md`: system overview and data flow.
- `/.context/configuration.md`: env vars and runtime configuration.
- `/.context/trading_backends.md`: backend interface + capability differences.
- `/.context/solana.md`: Solana wallet/key format + Jupiter notes.
- `/.context/mac_build.md`: macOS PyInstaller build.
- `/.context/testing.md`: how to run unit/integration tests.
- `/.context/maintenance.md`: how to keep docs accurate.

### Trading backends
- `src/backend/trading/base_trading_api.py`: `BaseTradingAPI` defines a unified interface.
- `src/backend/trading/types.py`: shared dataclasses/enums (`OrderResult`, etc.).
- `src/backend/trading/factory.py`: `TradingBackendFactory` creates backends.
- `src/backend/trading/hyperliquid_api.py`: updated to `HyperliquidAPI(BaseTradingAPI)` and returns `OrderResult`.
- `src/backend/trading/solana_dex_api.py`: `SolanaDexAPI(BaseTradingAPI)` swaps via Jupiter.
- `src/backend/trading/jupiter_client.py`: Jupiter v6 quote + swap transaction builder.
- `src/backend/trading/solana_token_registry.py`: symbol→mint mapping + decimals.

### Configuration
- `src/backend/config_loader.py` supports `TRADING_BACKEND` plus Solana env vars.
- `.env.example` added.

### macOS packaging
- `build_scripts/nof1ai.spec`, `build_scripts/build_mac.py`, `build_scripts/README.md`.

### Testing scaffolding
- `pytest.ini`
- Unit tests:
  - `tests/backend/trading/test_base_trading_api.py`
  - `tests/backend/trading/test_factory.py`
  - `tests/backend/trading/test_solana_token_registry.py`
- Integration test template:
  - `tests/integration/test_solana_devnet.py` (gated via `RUN_INTEGRATION_TESTS=1`)

## Known issues / tech debt

1. **Solana backend feature gaps:**
   - `get_recent_fills()` returns empty; open orders aren’t applicable for swaps.
   - TP/SL not supported on DEX (currently returns `OrderResult(success=False, error=...)`).

2. **Docs/config drift risk:**
   - Keep `/.context/solana.md`, `/.context/configuration.md`, and `README.md` in sync whenever Solana key handling or env vars change.

3. **Installability on macOS (PEP 668):**
   - Homebrew-managed Python may block system-wide installs.
   - Recommended: use a repo-local virtualenv (`python3 -m venv .venv`).

4. **Repo hygiene:**
   - Ensure `.venv/` and `__pycache__/` stay ignored.

## Next steps
1. Keep docs current:
   - Review `/.context/status.md`, `/.context/solana.md`, `/.context/configuration.md` when code/config changes.

2. Verify install/test workflow (recommended):
   ```bash
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -U pip
   python -m pip install -r requirements.txt
   python -m pytest
   ```

3. Optionally run mac build (on macOS):
   ```bash
   python build_scripts/build_mac.py --clean
   ```
