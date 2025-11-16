# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['Conciliador.py'],
    pathex=[],
    binaries=[],
    datas=[('C:/Users/HelioEspinosa/PayU/Sitio Facturacion - Documentos/02 Facturacion/02 MEC LATAM/04.InvoicesLatam/Informes Python- Facturacion/Aplicativo conciliaciones/Logos/ICONO/logo2.ico', '.')],
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='Conciliador',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:\\Users\\HelioEspinosa\\PayU\\Sitio Facturacion - Documentos\\02 Facturacion\\02 MEC LATAM\\04.InvoicesLatam\\Informes Python- Facturacion\\Aplicativo conciliaciones\\Logos\\ICONO\\logo2.ico'],
)
