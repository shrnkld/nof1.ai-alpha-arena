# macOS build

## Overview
This repo includes scripts to build a native macOS `.app` bundle using PyInstaller.

Key files:
- `build_scripts/build_mac.py` (main driver script)
- `build_scripts/nof1ai.spec` (PyInstaller spec)
- `build_scripts/README.md` (packaging notes)

## Prerequisites
- macOS host machine
- Python environment with:
  - `pyinstaller`
  - `pywebview`
  - `nicegui`

The build script validates these imports.

## Build commands
From repo root:

```bash
# Clean build + build .app + create DMG
python build_scripts/build_mac.py --clean
```

Optional:
```bash
# Skip DMG creation
python build_scripts/build_mac.py --clean --no-dmg

# Code-sign (requires Apple Developer ID)
python build_scripts/build_mac.py --clean --sign 'Developer ID Application: Your Name'
```

## Outputs
- `.app` bundle: `dist/nof1ai-alpha-arena.app`
- DMG: `dist/nof1ai-alpha-arena-mac.dmg`

## Notes
- Unsigned apps will require user approval:
  - Right-click → Open (first launch)
  - or allow in System Settings → Privacy & Security

## Troubleshooting
- If the app launches but cannot access network: check macOS permissions / firewall.
- If PyInstaller misses modules: update hidden imports in `build_scripts/nof1ai.spec`.
