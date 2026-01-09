# macOS Build Instructions

This directory contains scripts for building nof1.ai Alpha Arena as a native macOS application.

## 📋 Prerequisites

1. **macOS** - Catalina (10.15) or later
2. **Python 3.10+** - Installed and in PATH
3. **Dependencies** - All project dependencies installed

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# From project root
pip install -r requirements.txt
```

### 2. Build the App

```bash
# Simple build (no code signing)
python build_scripts/build_mac.py

# Clean build
python build_scripts/build_mac.py --clean

# Build with code signing
python build_scripts/build_mac.py --sign "Developer ID Application: Your Name"

# Build without DMG
python build_scripts/build_mac.py --no-dmg
```

### 3. Test the App

```bash
# Open the built app
open dist/nof1ai-alpha-arena.app
```

## 📦 Build Output

After building, you'll find:

- **`dist/nof1ai-alpha-arena.app`** - The macOS application bundle
- **`dist/nof1ai-alpha-arena-mac.dmg`** - DMG installer for distribution

## 🔧 Build Process

The build script performs these steps:

1. **Clean** - Remove previous build artifacts (if `--clean`)
2. **Check Dependencies** - Verify PyInstaller, NiceGUI, etc. are installed
3. **Build** - Run PyInstaller with `nof1ai.spec`
4. **Verify** - Check bundle structure and size
5. **Code Sign** - Sign with Developer ID (if `--sign` provided)
6. **Create DMG** - Package as installer (unless `--no-dmg`)

## 🔐 Code Signing (Optional)

To distribute outside the Mac App Store, you need a **Developer ID certificate**:

### Get a Developer ID:
1. Enroll in [Apple Developer Program](https://developer.apple.com/programs/) ($99/year)
2. Create a **Developer ID Application** certificate
3. Download and install in Keychain

### Sign the App:
```bash
python build_scripts/build_mac.py --sign "Developer ID Application: Your Name (TEAM_ID)"
```

### Verify Signature:
```bash
codesign --verify --deep --strict --verbose=2 dist/nof1ai-alpha-arena.app
```

## 🎯 Distribution

### For Unsigned Apps:
Users will see "App from unidentified developer" warning.

**First-time users must:**
1. Right-click the app → **Open**
2. Click **Open** in the dialog
3. Or: System Settings → Privacy & Security → **Open Anyway**

### For Signed Apps:
No warnings! Users can double-click to open.

### Notarization (Advanced):
For the best user experience, notarize with Apple:

```bash
# Submit for notarization
xcrun notarytool submit dist/nof1ai-alpha-arena-mac.dmg \
  --apple-id your@email.com \
  --team-id YOUR_TEAM_ID \
  --password app-specific-password \
  --wait

# Staple the notarization ticket
xcrun stapler staple dist/nof1ai-alpha-arena-mac.dmg
```

## 🐛 Troubleshooting

### Build Fails with Import Errors

**Problem:** PyInstaller can't find a module

**Solution:** Add to `hiddenimports` in `nof1ai.spec`:
```python
hiddenimports=[
    'your_missing_module',
    ...
]
```

### App Crashes on Launch

**Problem:** Missing runtime dependencies

**Solution:** Check `Console.app` for error messages, add missing imports to spec file

### Large Bundle Size

**Problem:** App is >500 MB

**Solution:** Add more packages to `excludes` in `nof1ai.spec`:
```python
excludes=[
    'matplotlib',
    'scipy',
    'unnecessary_package',
    ...
]
```

### Code Signing Fails

**Problem:** Certificate not found

**Solution:** 
1. Check certificates: `security find-identity -v -p codesigning`
2. Use exact name from output
3. Ensure certificate is valid (not expired)

## 📊 Expected Build Times

- **Clean build:** 3-5 minutes
- **Incremental build:** 1-2 minutes
- **DMG creation:** 30 seconds

## 🔍 Manual Build (Advanced)

If you prefer to run PyInstaller directly:

```bash
cd build_scripts
pyinstaller nof1ai.spec --clean --noconfirm
```

## 📝 Build Artifacts

```
dist/
├── nof1ai-alpha-arena.app/          # macOS application bundle
│   └── Contents/
│       ├── MacOS/                    # Executable
│       ├── Resources/                # Assets, data files
│       └── Info.plist                # Bundle metadata
└── nof1ai-alpha-arena-mac.dmg       # DMG installer
```

## 🎨 Customization

### Change App Icon:
1. Create `icon.icns` file (1024x1024 PNG → icns)
2. Update `nof1ai.spec`:
   ```python
   icon='../assets/icon.icns'
   ```

### Change Bundle Name:
Update in `nof1ai.spec`:
```python
app_name = 'your-app-name'
bundle_identifier = 'com.yourcompany.yourapp'
```

## 🆘 Support

For build issues:
1. Check PyInstaller docs: https://pyinstaller.org/
2. Check NiceGUI docs: https://nicegui.io/
3. Open an issue on GitHub

## 📄 License

Same as main project (see LICENSE file).
