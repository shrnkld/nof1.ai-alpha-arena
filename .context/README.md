# @.context (Project Context)

This folder is the single source of truth for “how this repo works” so a new contributor (or an AI coding agent) can jump in quickly.

## What’s inside

- `status.md` — current state of the project (what’s done / what’s broken / what’s next)
- `architecture.md` — high-level system architecture and data flow
- `configuration.md` — `.env` keys and runtime configuration
- `trading_backends.md` — backend interface + Hyperliquid + Solana backend notes
- `solana.md` — Solana-specific wallet + Jupiter notes
- `mac_build.md` — macOS packaging with PyInstaller
- `testing.md` — how to run tests and what is covered
- `maintenance.md` — how to keep these docs up to date

## Conventions

- Keep docs concise and practical.
- Prefer exact file paths and commands.
- When code changes, update `status.md` and the relevant doc.

## Quick commands

```bash
# status
sed -n '1,200p' .context/status.md | cat

# architecture
sed -n '1,200p' .context/architecture.md | cat

# configuration
sed -n '1,200p' .context/configuration.md | cat

# backends
sed -n '1,200p' .context/trading_backends.md | cat
```
