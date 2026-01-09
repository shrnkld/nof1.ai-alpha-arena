# Implementation Plan

[Overview]
Bring the repo into a maintainable “memory bank” state by completing the `.context/` documentation set, then stabilising the multi-backend trading integration by fixing remaining backend-coupling bugs, correcting user-facing README/docs, verifying dependencies, and running the test suite.

This project is a local-first AI trading bot with a NiceGUI desktop UI (`main.py`) and a backend engine (`src/backend/bot_engine.py`) that drives decisions via an LLM agent and executes trades via a pluggable trading backend. The multi-backend architecture (factory + `BaseTradingAPI`) and Solana/Jupiter backend exist already, plus a macOS PyInstaller build pipeline.

The immediate need is continuity: future work (especially adding EVM backends and advanced features) will be error-prone without reliable, up-to-date repo documentation. Therefore, the plan prioritises:

1) Completing the `.context/` docs so the codebase is navigable and operational requirements are explicit.
2) Fixing the known functional bug in `TradingBotEngine` where it still references `self.hyperliquid` (breaking Solana backend usage and violating the new abstraction).
3) Aligning user-facing documentation (README + `.context/solana.md`) with the actual Solana key format expected by the code.
4) Verifying the Solana dependency set (notably the `spl-token` package import path) so installs are reliable.
5) Running tests and addressing failures (unit tests first; integration tests gated).

The guiding principle is to make the **default developer path** succeed: clone → install deps → configure `.env` → run app/tests, without surprising runtime errors.

[Types]
No new runtime type system changes are required; we will document and validate the existing shared types used across trading backends.

Existing relevant types (already in repo):
- `src/backend/trading/types.py`
  - `OrderResult` dataclass (standardised order execution result across backends)
  - (Other enums/dataclasses as defined in-file)

Any type adjustments should be avoided unless tests demonstrate a concrete mismatch, because the current objective is documentation + stabilisation rather than expanding the domain model.

[Files]
Complete the `.context` doc set and then apply small, targeted fixes in code/docs; no large refactors.

### New files to be created (documentation)
Create the following files under `/.context/` (they are referenced by `.context/README.md` but do not exist yet):

1. `/.context/architecture.md`
   - Purpose: High-level architecture + data flow.
   - Must include: UI ↔ bot engine ↔ trading backend ↔ external services (TAAPI, OpenRouter/OpenAI, exchanges, Solana RPC/Jupiter).

2. `/.context/configuration.md`
   - Purpose: Canonical list of config keys (from `.env.example` + `src/backend/config_loader.py`) with explanations.
   - Must include: required vs optional keys, safe defaults, and “minimal config to run”.

3. `/.context/trading_backends.md`
   - Purpose: How the backend plugin architecture works.
   - Must include: `BaseTradingAPI`, `TradingBackendFactory`, `TRADING_BACKEND`, backend capability differences (perps vs spot), and feature gaps (TP/SL on Solana).

4. `/.context/solana.md`
   - Purpose: Solana-specific operational notes.
   - Must include: exact required `SOLANA_PRIVATE_KEY` format used by `SolanaDexAPI` (`base58.b58decode` → `Keypair.from_bytes`), how to generate/export it, devnet testing notes, and safety warnings.

5. `/.context/mac_build.md`
   - Purpose: macOS packaging process.
   - Must include: `build_scripts/build_mac.py` usage, dependencies, artefact locations, code signing notes.

6. `/.context/testing.md`
   - Purpose: How to run unit vs integration tests.
   - Must include: `pytest.ini` markers, env gating for integration tests, and recommended CI-like commands.

7. `/.context/maintenance.md`
   - Purpose: How contributors keep docs accurate.
   - Must include: update triggers, review checklist, and “definition of done” for doc updates.

### Existing files to be modified (stabilisation)

1. `src/backend/bot_engine.py`
   - Fix remaining `self.hyperliquid` usage:
     - In `TradingBotEngine.start()` initial account value retrieval.
     - In manual-mode proposal creation path (price lookup).
   - Replace with `self.trading_api`.

2. `README.md`
   - Fix encoding/replacement-character artefacts in headings.
   - Update Solana key instructions to match code expectations (base58 secret key bytes).
   - Ensure British English spellings are preserved.

3. `requirements.txt`
   - Verify whether `spl-token>=0.2.0` is the correct PyPI package for imports `spl.token.*`.
   - If incorrect, replace with the correct dependency name/version and update docs accordingly.

4. `.context/status.md`
   - Update “What’s implemented” and “Next steps” to reflect the newly added `.context/*.md` files and the order of stabilisation work.

### Files to read/validate as part of this work (no edits unless needed)
- `.env.example` (ensure docs align)
- `src/backend/config_loader.py` (authoritative config key list)
- `src/backend/trading/solana_token_registry.py` (token mint mapping details)
- `src/backend/trading/jupiter_client.py` (Jupiter endpoints and behaviour)

[Functions]
Only small modifications are required.

### Modified functions
1. `TradingBotEngine.start` in `src/backend/bot_engine.py`
   - Current issue: calls `await self.hyperliquid.get_user_state()`.
   - Change: call `await self.trading_api.get_user_state()`.

2. Manual-mode proposal creation block inside `TradingBotEngine._main_loop` in `src/backend/bot_engine.py`
   - Current issue: calls `await self.hyperliquid.get_current_price(asset)`.
   - Change: call `await self.trading_api.get_current_price(asset)`.

No new functions are required for this stabilisation pass.

[Classes]
No new classes are required.

### Modified classes
- `TradingBotEngine` in `src/backend/bot_engine.py`
  - Ensure it is fully backend-agnostic by removing the last remaining direct Hyperliquid references.

[Dependencies]
We will not add new major dependencies; we will verify and correct an existing requirement to ensure Solana imports work reliably.

- Validate whether `spl-token` on PyPI provides `spl.token.async_client.AsyncToken` and `spl.token.constants.TOKEN_PROGRAM_ID` as imported by `src/backend/trading/solana_dex_api.py`.
- If it does not, replace with the correct package (and pin a compatible version range), then update docs (`.context/solana.md`, `.context/configuration.md`, README).

[Testing]
Run the test suite with a focus on unit tests; integration tests remain opt-in.

- Primary: `pytest` (uses `pytest.ini` with strict markers).
- Ensure unit tests pass:
  - `tests/backend/trading/test_base_trading_api.py`
  - `tests/backend/trading/test_factory.py`
  - `tests/backend/trading/test_solana_token_registry.py`
- Integration tests:
  - `tests/integration/test_solana_devnet.py` only when `RUN_INTEGRATION_TESTS=1` (as documented).

If tests fail due to environment/network issues, separate “code defect” from “external dependency” and document the resolution path in `.context/status.md`.

[Implementation Order]
Execute documentation first, then functional fixes, then verification.

1. Create the missing `.context` docs:
   - `architecture.md`, `configuration.md`, `trading_backends.md`, `solana.md`, `mac_build.md`, `testing.md`, `maintenance.md`.
2. Update `.context/status.md` to reference the new docs and reflect the stabilisation priorities.
3. Fix `TradingBotEngine` backend coupling by replacing `self.hyperliquid` references with `self.trading_api`.
4. Fix `README.md` encoding artefacts and align Solana key instructions with actual code expectations.
5. Verify `requirements.txt` Solana dependency correctness (especially `spl-token`) and update if needed.
6. Run unit tests (`pytest`) and fix any resulting code issues.
7. Optionally run integration tests (gated) and document any required devnet setup.
8. Re-check `git status` to summarise all uncommitted changes and ensure the repository is left in a coherent state.
