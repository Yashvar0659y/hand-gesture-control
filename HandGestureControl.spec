# -*- mode: python ; coding: utf-8 -*-
"""Portable PyInstaller spec for Hand Scroll Controller.

Build from the project root:
    pyinstaller --noconfirm HandGestureControl.spec
"""

import sys
from PyInstaller.utils.hooks import collect_all

datas = []
binaries = []
hiddenimports = ["pyautogui", "numpy", "PIL"]

for package in ("mediapipe", "cv2"):
    pkg_datas, pkg_binaries, pkg_hiddenimports = collect_all(package)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hiddenimports

if sys.platform == "darwin":
    hiddenimports.append("AppKit")

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='HandGestureControl',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='HandGestureControl',
)
app = BUNDLE(
    coll,
    name='Hand Scroll Controller.app',
    icon=None,
    bundle_identifier='com.handscroll.controller',
    info_plist={
        'CFBundleName': 'Hand Scroll Controller',
        'CFBundleDisplayName': 'Hand Scroll Controller',
        'CFBundleIdentifier': 'com.handscroll.controller',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleVersion': '1.0.0',
        'NSCameraUsageDescription': 'Hand Scroll Controller uses your camera to detect hand gestures for scrolling.',
        'NSHighResolutionCapable': True,
    },
)
