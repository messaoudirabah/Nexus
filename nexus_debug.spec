# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Add static files and database
added_files = [
    ('backend', 'backend'),
    ('frontend/dist', 'frontend/dist'),
    ('nexus.png', '.'),
    ('nexus.ico', '.'),
    ('LICENSE.txt', '.')
]

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=added_files,
    hiddenimports=[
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
    name='Nexus_DEBUG',
    debug=True, # Deep debug enabled
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True, # CONSOLE ENABLED FOR DEBUGGING
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='nexus.ico',
)
