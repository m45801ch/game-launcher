# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyInstaller.utils.hooks import collect_all
from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo,
    StringFileInfo,
    StringStruct,
    StringTable,
    VarFileInfo,
    VarStruct,
    VSVersionInfo,
)
sys.path.insert(0, SPECPATH)
from version import APP_DISPLAY_VERSION, APP_VERSION, APP_VERSION_TUPLE, PACKAGE_NAME

ICON_PATH = os.path.join(SPECPATH, 'assets', 'icon.ico')
ICON_PNG_PATH = os.path.join(SPECPATH, 'assets', 'icon.png')

VS_VERSION_INFO = VSVersionInfo(
    ffi=FixedFileInfo(
        filevers=APP_VERSION_TUPLE,
        prodvers=APP_VERSION_TUPLE,
        mask=0x3f,
        flags=0x0,
        OS=0x40004,
        fileType=0x1,
        subtype=0x0,
        date=(0, 0),
    ),
    kids=[
        StringFileInfo([
            StringTable('040904B0', [
                StringStruct('CompanyName', 'GIGI'),
                StringStruct('FileDescription', f'我的本地遊戲啟動器 {APP_DISPLAY_VERSION}'),
                StringStruct('FileVersion', APP_VERSION),
                StringStruct('InternalName', PACKAGE_NAME),
                StringStruct('LegalCopyright', 'Copyright (c) 2026 GIGI'),
                StringStruct('OriginalFilename', f'{PACKAGE_NAME}.exe'),
                StringStruct('ProductName', '我的本地遊戲啟動器'),
                StringStruct('ProductVersion', APP_VERSION),
            ])
        ]),
        VarFileInfo([VarStruct('Translation', [1033, 1200])]),
    ],
)

datas = [
    (ICON_PATH, 'assets'),
    (ICON_PNG_PATH, 'assets'),
]
binaries = []
hiddenimports = []
tmp_ret = collect_all('tkinterdnd2')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

a = Analysis(
    ['game_launcher.py'],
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
    name=PACKAGE_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=ICON_PATH,
    version=VS_VERSION_INFO,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=PACKAGE_NAME,
)
