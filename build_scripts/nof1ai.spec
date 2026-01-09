# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for nof1.ai Alpha Arena macOS build.

This spec file configures how PyInstaller bundles the application
into a native macOS .app bundle.
"""

import sys
from pathlib import Path

# Get the project root directory
project_root = Path.cwd()

# Application metadata
app_name = 'nof1ai-alpha-arena'
bundle_identifier = 'ai.nof1.alpha-arena'
version = '2.0.0'

block_cipher = None

# Analysis: Collect all Python files and dependencies
a = Analysis(
    ['../main.py'],
    pathex=[str(project_root)],
    binaries=[],
    datas=[
        # Include assets
        ('../assets', 'assets'),
        # Include README files
        ('../README.md', '.'),
        ('../LICENSE', '.'),
    ],
    hiddenimports=[
        # Core dependencies
        'nicegui',
        'plotly',
        'pandas',
        'sqlalchemy',
        'aiohttp',
        'asyncio',
        
        # Hyperliquid
        'hyperliquid',
        'hyperliquid.exchange',
        'hyperliquid.info',
        'hyperliquid.utils',
        'eth_account',
        'web3',
        
        # Solana
        'solana',
        'solana.rpc',
        'solana.rpc.async_api',
        'solders',
        'solders.keypair',
        'solders.pubkey',
        'solders.transaction',
        'solders.signature',
        'spl',
        'spl.token',
        'spl.token.async_client',
        'httpx',
        'base58',
        
        # LLM
        'openai',
        'requests',
        
        # GUI
        'pywebview',
        
        # Utilities
        'dotenv',
        'logging',
        'json',
        'datetime',
        'typing',
        'dataclasses',
        'enum',
        'pathlib',
        'collections',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude unnecessary packages to reduce bundle size
        'matplotlib',
        'scipy',
        'numpy.distutils',
        'tkinter',
        'PyQt5',
        'PyQt6',
        'PySide2',
        'PySide6',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# PYZ: Create Python archive
pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher
)

# EXE: Create executable
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=app_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No console window on macOS
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# COLLECT: Collect all files for the bundle
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=app_name,
)

# BUNDLE: Create macOS .app bundle
app = BUNDLE(
    coll,
    name=f'{app_name}.app',
    icon=None,  # Add icon path if you have one: '../assets/icon.icns'
    bundle_identifier=bundle_identifier,
    version=version,
    info_plist={
        'CFBundleName': 'nof1.ai Alpha Arena',
        'CFBundleDisplayName': 'nof1.ai Alpha Arena',
        'CFBundleIdentifier': bundle_identifier,
        'CFBundleVersion': version,
        'CFBundleShortVersionString': version,
        'CFBundlePackageType': 'APPL',
        'CFBundleSignature': '????',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.15.0',  # macOS Catalina or later
        'NSRequiresAquaSystemAppearance': False,  # Support dark mode
        'NSHumanReadableCopyright': 'Copyright © 2025 nof1.ai',
        'CFBundleDocumentTypes': [],
        'NSPrincipalClass': 'NSApplication',
        'NSAppleScriptEnabled': False,
        # Network permissions
        'NSAppTransportSecurity': {
            'NSAllowsArbitraryLoads': True
        },
    },
)
