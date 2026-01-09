# Maintenance (keeping `.context` accurate)

## Goal
The `.context/` folder is the repo’s “memory bank”: it should let a new contributor (or an AI agent) pick up the project quickly and safely.

## What must stay true
- `.context/status.md` reflects the current reality (not aspirational).
- Each major subsystem has a short, factual doc (architecture/configuration/backends/etc.).
- Docs reference exact file paths and runnable commands.

## Update triggers
Update `.context` whenever you:
- Add/modify a trading backend or change the `BaseTradingAPI` interface.
- Add new env vars, change defaults, or rename config keys.
- Change how Solana keys/wallets are handled.
- Change the macOS packaging pipeline.
- Add or change tests/markers, or alter how integration tests are gated.

## Definition of done for changes
When a feature/fix is merged:
1) Update `/.context/status.md`:
   - what changed
   - what still doesn’t work
   - next steps
2) Update the relevant doc:
   - `architecture.md` for system flow
   - `configuration.md` for env vars
   - `trading_backends.md` for backend behaviour
   - `solana.md` for wallet/Jupiter specifics
   - `mac_build.md` for packaging
   - `testing.md` for test commands

## Review checklist (quick)
- [ ] Commands in docs are copy/paste runnable
- [ ] Config keys match `.env.example` / `config_loader.py`
- [ ] Known issues are not duplicated or contradictory
- [ ] Docs use British English spellings

## Suggested cadence
- At minimum: update docs in the same PR/commit as the change.
- If work is exploratory: update `status.md` at the end of the session.
