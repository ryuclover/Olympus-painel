import sys
from pathlib import Path

# Garante que `backend/` esteja no sys.path ao rodar pytest ou scripts dentro de `backend/tests/`
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
