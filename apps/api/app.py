"""
app.py — Entrypoint fino da API REST do Olympus Painel.
Sobe em http://localhost:9001 (ou porta definida em PORT).
"""
import logging
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from olympus_api import create_app  # noqa: E402
from olympus_api.config import Settings  # noqa: E402

settings = Settings()
app = create_app(settings)

if __name__ == "__main__":
    from waitress import serve

    logger = logging.getLogger(__name__)
    logger.info("Olympus-Painel backend rodando em http://0.0.0.0:%s", settings.port)
    serve(app, host="0.0.0.0", port=settings.port, threads=8)
