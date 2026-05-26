# -*- mode: python ; coding: utf-8 -*-
from __future__ import annotations
import platform
from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(__file__).resolve().parent
hiddenimports = collect_submodules('PySide6')

datas = [
    (str(ROOT / 'config'), 'config'),
    (str(ROOT / 'presets'), 'presets'),
    (str(ROOT / 'templates'), 'templates'),
]

is_macos = platform.system() == 'Darwin'
app_name = 'YTB_Auto_Documentary_Studio'

analysis = Analysis(
    ['app.py'],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    [],
    name=app_name,
    console=False,
)

if is_macos:
    app = BUNDLE(
        exe,
        name=f'{app_name}.app',
        icon=None,
        bundle_identifier='com.ytb.auto.documentary.studio',
    )
