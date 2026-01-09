#!/usr/bin/env python3
"""
macOS build script for nof1.ai Alpha Arena.

This script automates the process of building a native macOS .app bundle
using PyInstaller, with optional code signing and DMG creation.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


class MacOSBuilder:
    """Builder for creating macOS .app bundles."""
    
    def __init__(self):
        """Initialize builder with project paths."""
        self.project_root = Path(__file__).parent.parent
        self.build_scripts_dir = Path(__file__).parent
        self.spec_file = self.build_scripts_dir / "nof1ai.spec"
        self.dist_dir = self.project_root / "dist"
        self.build_dir = self.project_root / "build"
        self.app_name = "nof1ai-alpha-arena.app"
        
    def clean(self):
        """Clean previous build artifacts."""
        print("🧹 Cleaning previous builds...")
        
        if self.dist_dir.exists():
            shutil.rmtree(self.dist_dir)
            print(f"   Removed {self.dist_dir}")
        
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
            print(f"   Removed {self.build_dir}")
        
        print("✅ Clean complete\n")
    
    def check_dependencies(self):
        """Check if required dependencies are installed."""
        print("🔍 Checking dependencies...")
        
        # Check PyInstaller
        try:
            import PyInstaller
            print(f"   ✅ PyInstaller {PyInstaller.__version__}")
        except ImportError:
            print("   ❌ PyInstaller not found")
            print("   Install with: pip install pyinstaller")
            sys.exit(1)
        
        # Check pywebview
        try:
            import webview
            print(f"   ✅ pywebview installed")
        except ImportError:
            print("   ❌ pywebview not found")
            print("   Install with: pip install pywebview[qt]")
            sys.exit(1)
        
        # Check NiceGUI
        try:
            import nicegui
            print(f"   ✅ NiceGUI {nicegui.__version__}")
        except ImportError:
            print("   ❌ NiceGUI not found")
            print("   Install with: pip install nicegui")
            sys.exit(1)
        
        print("✅ All dependencies found\n")
    
    def build_app(self):
        """Build the .app bundle using PyInstaller."""
        print("🔨 Building macOS .app bundle...")
        
        # Change to build_scripts directory
        os.chdir(self.build_scripts_dir)
        
        # Run PyInstaller
        cmd = [
            "pyinstaller",
            str(self.spec_file),
            "--clean",
            "--noconfirm",
        ]
        
        print(f"   Running: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ Build failed!")
            print(result.stderr)
            sys.exit(1)
        
        print("✅ Build complete\n")
        
        # Change back to project root
        os.chdir(self.project_root)
    
    def verify_app(self):
        """Verify the .app bundle was created successfully."""
        print("🔍 Verifying .app bundle...")
        
        app_path = self.dist_dir / self.app_name
        
        if not app_path.exists():
            print(f"❌ App bundle not found at {app_path}")
            sys.exit(1)
        
        # Check bundle structure
        contents_dir = app_path / "Contents"
        macos_dir = contents_dir / "MacOS"
        resources_dir = contents_dir / "Resources"
        
        if not contents_dir.exists():
            print("❌ Invalid bundle structure: Contents directory missing")
            sys.exit(1)
        
        if not macos_dir.exists():
            print("❌ Invalid bundle structure: MacOS directory missing")
            sys.exit(1)
        
        print(f"   ✅ Bundle structure valid")
        print(f"   📦 Location: {app_path}")
        
        # Get bundle size
        size_bytes = sum(f.stat().st_size for f in app_path.rglob('*') if f.is_file())
        size_mb = size_bytes / (1024 * 1024)
        print(f"   📊 Bundle size: {size_mb:.1f} MB")
        
        print("✅ Verification complete\n")
    
    def code_sign(self, identity: str = None):
        """
        Code sign the .app bundle (optional).
        
        Args:
            identity: Developer ID to sign with (e.g., "Developer ID Application: Your Name")
        """
        if not identity:
            print("⚠️  Skipping code signing (no identity provided)")
            print("   To sign: python build_mac.py --sign 'Developer ID Application: Your Name'\n")
            return
        
        print(f"✍️  Code signing with identity: {identity}")
        
        app_path = self.dist_dir / self.app_name
        
        cmd = [
            "codesign",
            "--deep",
            "--force",
            "--verify",
            "--verbose",
            "--sign", identity,
            str(app_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ Code signing failed!")
            print(result.stderr)
            print("   Continuing without signature...\n")
            return
        
        print("✅ Code signing complete\n")
    
    def create_dmg(self):
        """Create a DMG installer for distribution."""
        print("💿 Creating DMG installer...")
        
        app_path = self.dist_dir / self.app_name
        dmg_path = self.dist_dir / "nof1ai-alpha-arena-mac.dmg"
        
        # Remove existing DMG
        if dmg_path.exists():
            dmg_path.unlink()
        
        cmd = [
            "hdiutil", "create",
            "-volname", "nof1.ai Alpha Arena",
            "-srcfolder", str(app_path),
            "-ov",
            "-format", "UDZO",
            str(dmg_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ DMG creation failed!")
            print(result.stderr)
            return
        
        # Get DMG size
        size_mb = dmg_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ DMG created: {dmg_path}")
        print(f"   📊 DMG size: {size_mb:.1f} MB")
        
        print("✅ DMG creation complete\n")
    
    def print_summary(self):
        """Print build summary."""
        print("=" * 60)
        print("🎉 BUILD COMPLETE!")
        print("=" * 60)
        print(f"\n📦 Application: {self.dist_dir / self.app_name}")
        print(f"💿 Installer: {self.dist_dir / 'nof1ai-alpha-arena-mac.dmg'}")
        print("\n📝 Next steps:")
        print("   1. Test the app: open dist/nof1ai-alpha-arena.app")
        print("   2. Distribute the DMG file")
        print("   3. Users can drag .app to Applications folder")
        print("\n⚠️  Note: App is unsigned. Users may need to:")
        print("   - Right-click → Open (first time)")
        print("   - Or: System Settings → Privacy & Security → Allow")
        print("=" * 60)
        print()


def main():
    """Main build function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Build nof1.ai Alpha Arena for macOS")
    parser.add_argument("--clean", action="store_true", help="Clean before building")
    parser.add_argument("--sign", type=str, help="Code signing identity")
    parser.add_argument("--no-dmg", action="store_true", help="Skip DMG creation")
    
    args = parser.parse_args()
    
    builder = MacOSBuilder()
    
    print("\n" + "=" * 60)
    print("🚀 nof1.ai Alpha Arena - macOS Build Script")
    print("=" * 60)
    print()
    
    # Clean if requested
    if args.clean:
        builder.clean()
    
    # Check dependencies
    builder.check_dependencies()
    
    # Build app
    builder.build_app()
    
    # Verify app
    builder.verify_app()
    
    # Code sign if identity provided
    if args.sign:
        builder.code_sign(args.sign)
    
    # Create DMG unless skipped
    if not args.no_dmg:
        builder.create_dmg()
    
    # Print summary
    builder.print_summary()


if __name__ == "__main__":
    main()
