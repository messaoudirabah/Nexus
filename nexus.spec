# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Add static files and database
added_files = [
    ('backend', 'backend'),
    ('frontend/dist', 'frontend/dist'),
    ('services', 'services'),
    ('ui', 'ui'),
    ('nexus.png', '.'),
    ('nexus.ico', '.'),
    ('LICENSE.txt', '.')
]

# Note: finances.db should NOT be bundled inside the EXE 
# but placed in the root folder by the installer to allow persistence.

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=added_files,
    hiddenimports=[
        'PyQt5', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.QtWidgets',
        'uvicorn.logging', 'uvicorn.loops', 'uvicorn.loops.auto', 
        'uvicorn.protocols', 'uvicorn.protocols.http', 'uvicorn.protocols.http.auto', 
        'uvicorn.protocols.websockets', 'uvicorn.protocols.websockets.auto', 
        'uvicorn.lifespan', 'uvicorn.lifespan.on', 'fastapi', 'pydantic', 
        'requests', 'webview', 'clr',
        'encodings.utf_8', 'encodings.cp1252', 'encodings.latin_1',
        'pkg_resources.py2_warn'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Nexus Finance Pro',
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
    icon='nexus.ico',
)
