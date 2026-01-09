# Solana backend (Jupiter)

## What it is
The Solana backend is a spot swap executor that routes trades through Jupiter.

Key files:
- `src/backend/trading/solana_dex_api.py` (`SolanaDexAPI`)
- `src/backend/trading/jupiter_client.py` (`JupiterClient`)
- `src/backend/trading/solana_token_registry.py`

## Safety first
- Use a dedicated wallet for development.
- Start on devnet whenever possible.
- Never commit private keys.

## Required configuration
- `SOLANA_RPC_URL`
  - Default: `https://api.mainnet-beta.solana.com`

- `SOLANA_PRIVATE_KEY`
  - **Must be base58-encoded secret key bytes**.
  - The code does:
    - `secret_key = base58.b58decode(SOLANA_PRIVATE_KEY)`
    - `Keypair.from_bytes(secret_key)`

If the key is in the wrong format, `SolanaDexAPI` will raise:
- `ValueError("Invalid SOLANA_PRIVATE_KEY format: ...")`

## Generating / exporting the key in the right format
The Solana CLI commonly stores keypairs as JSON arrays on disk. The backend **does not** accept that JSON directly.

Recommended workflow (one-time export):
1) Generate a keypair file:
```bash
solana-keygen new --outfile /path/to/wallet.json
```

2) Convert that keypair to base58 secret key bytes for `.env`.

If you don’t already have a conversion script, the most reliable approach is a tiny Python one-liner:
```bash
python - <<'PY'
import json
import base58
from pathlib import Path
p = Path('/path/to/wallet.json')
secret = bytes(json.loads(p.read_text()))
print(base58.b58encode(secret).decode())
PY
```

3) Put the printed value into `.env`:
```bash
SOLANA_PRIVATE_KEY=<base58 string>
```

## Devnet integration tests
There is an integration test template:
- `tests/integration/test_solana_devnet.py`

It is gated by environment to avoid accidental real transactions:
```bash
RUN_INTEGRATION_TESTS=1 pytest tests/integration -m devnet
```

## Behavioural differences vs Hyperliquid
- No open orders for swaps → `get_open_orders()` returns `[]`.
- Fills/history parsing not implemented → `get_recent_fills()` returns `[]`.
- TP/SL not supported natively → returns `OrderResult(success=False, error=...)`.

## Fees / performance tuning
Config keys:
- `SOLANA_SLIPPAGE_BPS`
- `SOLANA_PRIORITY_FEE_LAMPORTS`
- `SOLANA_COMPUTE_UNIT_LIMIT`

These are loaded by `SolanaDexAPI.__init__()`.

## Troubleshooting
- “Invalid SOLANA_PRIVATE_KEY format” → you likely pasted JSON/base64/hex; it must be **base58 secret bytes**.
- “Transaction simulation failed” → check RPC health, token mints, wallet SOL balance, and slippage.
