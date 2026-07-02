# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Tüm asset ve script matrisini buraya eksiksiz gömüyoruz
added_files = [
    ('main.py', '.'),
    ('egit.py', '.'),
    ('kayit_yap.py', '.'),
    ('ZorvianGuard_Logo.png', '.'),
    ('haarcascade_frontalface_default.xml', '.')
]

a = Analysis(
    ['installer.py'],
    pathex=[],
    binaries=[],
    datas=added_files,
    hiddenimports=[
        'win32com', 
        'win32com.client', 
        'pythoncom', 
        'win32api', 
        'PIL', 
        'PIL._imagingtk', 
        'PIL.ImageTk', 
        'PIL.Image', 
        'cv2', 
        'requests', 
        'keyboard'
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
    name='ZorvianGuard_Installer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Arka plandaki boş siyah CMD ekranını tamamen gizler
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)