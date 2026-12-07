# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec para o backend do Olympus Painel
# Gera: backend.exe (Windows, single file)

import sys
from pathlib import Path

block_cipher = None

hidden_imports = [
    # Flask e extensões
    'flask',
    'flask.templating',
    'flask_cors',
    'jinja2',
    'jinja2.ext',
    'werkzeug',
    'werkzeug.debug',
    'werkzeug.routing',
    'werkzeug.serving',
    # Servidor WSGI
    'waitress',
    'waitress.task',
    'waitress.channel',
    'waitress.server',
    # Utilitários
    'requests',
    'requests.adapters',
    'dotenv',
    'sqlite3',
    'json',
    'logging',
    'pathlib',
    'datetime',
    # Playwright (async e sync)
    'playwright',
    'playwright.sync_api',
    'playwright.async_api',
    'playwright._impl._driver',
    'playwright._impl._transport',
    'asyncio',
    # Módulos internos
    'core',
    'core.constantes',
    'core.db',
    'core.log_store',
    'core.paths',
    'core.telefone',
    'routes',
    'routes.agente',
    'routes.busca',
    'routes.config',
    'routes.contratos',
    'routes.dashboard',
    'routes.disparo_whatsapp',
    'routes.leads',
    'routes.templates',
    'routes.whatsapp_bot',
    'services',
    'services.buscar',
    'services.cep',
    'services.ia',
    'services.ia_hunter',
    'services.processar',
    'services.reunioes',
    'services.whatsapp_bot',
    'services.whatsapp_playwright',
    'scraper_google_maps',
    'scraper_google_maps.cli',
    'scraper_google_maps.core',
    'scraper_google_maps.extractor',
]

a = Analysis(
    ['app.py'],
    pathex=[str(Path('.').resolve())],
    binaries=[],
    datas=[
        (str(Path(sys.prefix) / 'Lib' / 'site-packages' / 'playwright' / 'driver' / 'package' / '.local-browsers'), 'playwright-browsers'),
        ('scraper_google_maps', 'scraper_google_maps'),
        ('.env', '.') if Path('.env').exists() else ('', ''),
    ],
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'numpy',
        'pandas',
        'PIL',
        'cv2',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

a.datas = [(dest, src, typ) for dest, src, typ in a.datas if src]

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='backend',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
