# Configuration

This project uses environment variables loaded via `python-dotenv`.

- Example file: `/.env.example`
- Loader: `src/backend/config_loader.py`
- At runtime, configuration is available as `CONFIG`.

## Minimal “works on my machine” setup
At minimum you need:

1) LLM provider credentials (whatever `TradingAgent` is configured to use)
2) TAAPI key (if indicators are enabled)
3) Trading backend credentials for your chosen backend

Then run:
```bash
python main.py
```

## Core bot settings
These keys are typically used by the bot/GUI:

- `TRADING_BACKEND`
  - Values: `hyperliquid` (default) or `solana`
  - Used by: `TradingBackendFactory` via `CONFIG["trading_backend"]`

- `TRADING_MODE`
  - Values: `auto` (default) or `manual`
  - Behaviour:
    - `auto`: execute trades immediately
    - `manual`: create proposals for approval

- `ASSETS`
  - List of assets (format depends on loader; see `config_loader.py`)

- `INTERVAL`
  - Candle interval (e.g. `5m`, `1h`)

## LLM configuration
LLM config is consumed by `src/backend/agent/decision_maker.py` (and potentially `src/llm_engine.py`).

Common keys you may see in `.env.example` / loader:
- Provider base URL (OpenAI-compatible)
- API key
- Model name

If you’re unsure, search for `os.getenv(` in:
- `src/backend/config_loader.py`
- `src/backend/agent/decision_maker.py`

## TAAPI (indicators)
- `TAAPI_SECRET`
  - Used by: `src/backend/indicators/taapi_client.py`

TAAPI is rate-limited. The bot engine sleeps between assets.

## Hyperliquid backend
Used when `TRADING_BACKEND=hyperliquid`.

Expected credentials are loaded by `src/backend/trading/hyperliquid_api.py` and/or config loader.

Typical values include:
- Private key or mnemonic
- Mainnet/testnet selector

## Solana backend
Used when `TRADING_BACKEND=solana`.

Required:
- `SOLANA_RPC_URL`
  - Default: `https://api.mainnet-beta.solana.com`

- `SOLANA_PRIVATE_KEY`
  - **Important:** must be a **base58-encoded secret key byte array** that can be decoded with:
    - `base58.b58decode(SOLANA_PRIVATE_KEY)`
    - then loaded via `solders.keypair.Keypair.from_bytes(...)`

Optional tuning:
- `SOLANA_SLIPPAGE_BPS`
- `SOLANA_PRIORITY_FEE_LAMPORTS`
- `SOLANA_COMPUTE_UNIT_LIMIT`

See `/.context/solana.md` for practical key generation and safety notes.

## Notes
- Do not commit real secrets.
- Prefer using a dedicated dev wallet for Solana devnet tests.
