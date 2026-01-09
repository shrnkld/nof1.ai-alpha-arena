# Testing

## Test runner
- Pytest config: `pytest.ini`
- Async support: `pytest-asyncio` (`asyncio_mode = auto`)

## Quick start
From repo root:
```bash
pytest
```

## Test types
### Unit tests
Fast, isolated tests under:
- `tests/backend/trading/`

Examples:
- `tests/backend/trading/test_base_trading_api.py`
- `tests/backend/trading/test_factory.py`
- `tests/backend/trading/test_solana_token_registry.py`

Recommended command:
```bash
pytest tests/backend/trading -m "not integration"
```

### Integration tests (gated)
Integration tests may involve network calls and/or real transactions.

- File: `tests/integration/test_solana_devnet.py`
- Gating env var (to reduce risk): `RUN_INTEGRATION_TESTS=1`

Run devnet integration tests:
```bash
RUN_INTEGRATION_TESTS=1 pytest tests/integration -m devnet
```

## Markers
Markers are defined in `pytest.ini`:
- `unit`
- `integration`
- `slow`
- `devnet`
- `mainnet`

Because `--strict-markers` is enabled, any new markers must be added to `pytest.ini`.

## Common failure modes
- Missing optional dependencies for Solana/Hyperliquid backends.
- Network/RPC outages affecting integration tests.
- Misconfigured environment variables.

When tests fail, classify as:
- code defect (fix in code)
- environment/dependency issue (fix docs/config)
