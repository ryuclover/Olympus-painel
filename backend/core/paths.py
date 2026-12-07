"""Caminhos centrais do app: onde ficam os recursos (read-only) e os dados (graváveis).

Dois modos de execução:
- Fonte (clone do repo, `python app.py`): recursos ficam na pasta `backend/`.
- Empacotado (PyInstaller, `sys.frozen`): código e recursos ficam em `sys._MEIPASS`,
  enquanto dados graváveis vão para `%APPDATA%\\OlympusPainel`.
"""

import os
import sys
from pathlib import Path

EMPACOTADO = bool(getattr(sys, "frozen", False))

# Este arquivo está em backend/core/paths.py -> parent.parent aponta para backend/
_DIR_FONTE = Path(__file__).resolve().parent.parent

if EMPACOTADO:
    DIR_RECURSOS = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    DIR_DADOS = Path(os.environ.get("APPDATA", str(Path.home()))) / "OlympusPainel"
else:
    DIR_RECURSOS = _DIR_FONTE
    DIR_DADOS = _DIR_FONTE


def caminho_recurso(*partes):
    """Caminho de um recurso read-only distribuído junto com o app."""
    return DIR_RECURSOS.joinpath(*partes)


def caminho_dados(*partes, criar_pai=False):
    """Caminho de um arquivo/pasta de dados do usuário (sempre gravável)."""
    caminho = DIR_DADOS.joinpath(*partes)
    if criar_pai:
        caminho.parent.mkdir(parents=True, exist_ok=True)
    return caminho


def garantir_pastas_de_dados():
    """Cria a estrutura de pastas graváveis (chamado no startup do app)."""
    DIR_DADOS.mkdir(parents=True, exist_ok=True)
    for sub in ("backups", "saidas", "logs"):
        (DIR_DADOS / sub).mkdir(parents=True, exist_ok=True)
