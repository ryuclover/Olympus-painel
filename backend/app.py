"""
app.py — Olympus-Painel backend.
Sobe em http://localhost:9001
"""
import logging
import os
import sys
import traceback
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
from flask import Flask, redirect, send_from_directory
from flask_cors import CORS

from core import db

load_dotenv(BASE_DIR / ".env")

UPLOAD_FOLDER = db.get_data_dir() / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=getattr(logging, os.environ.get("OLYMPUS_LOG_LEVEL", "INFO").upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
from core import log_store  # noqa: E402, F401 - ativa o MemoryLogHandler
from routes import register_blueprints  # noqa: E402

logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, origins=["http://localhost:9000", "http://127.0.0.1:9000", "null"])
register_blueprints(app)


@app.errorhandler(Exception)
def erro_generico(e):
    trace = traceback.format_exc()
    logger.error("Erro interno (na rota): %s\n%s", e, trace)
    return {"erro": "Erro interno do servidor", "traceback": trace}, 500


@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# Suporte para servir os frontends web e admin quando empacotados em contêiner (Google Cloud Run)
FRONTEND_DIST = BASE_DIR.parent / "dist"
ADMIN_DIST = BASE_DIR.parent / "olympus-admin" / "dist"


@app.route("/admin")
def redirect_admin():
    return redirect("/admin/")


@app.route("/admin/", defaults={"path": ""})
@app.route("/admin/<path:path>")
def serve_admin(path):
    if ADMIN_DIST.exists():
        arquivo = ADMIN_DIST / path
        if path and arquivo.is_file():
            return send_from_directory(ADMIN_DIST, path)
        return send_from_directory(ADMIN_DIST, "index.html")
    return {"erro": "Painel admin não compilado"}, 404


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_painel(path):
    if path.startswith("api/") or path.startswith("uploads/"):
        return {"erro": "Rota não encontrada"}, 404
    if FRONTEND_DIST.exists():
        arquivo = FRONTEND_DIST / path
        if path and arquivo.is_file():
            return send_from_directory(FRONTEND_DIST, path)
        return send_from_directory(FRONTEND_DIST, "index.html")
    return {"status": "Olympus API online", "versao": "1.8.0"}


with app.app_context():
    conn = db.conectar()
    db.preparar_banco(conn)
    conn.close()
    logger.info("Banco preparado.")

if __name__ == "__main__":
    from waitress import serve

    porta = int(os.environ.get("PORT", 9001))
    logger.info("Olympus-Painel backend rodando em http://0.0.0.0:%s", porta)
    serve(app, host="0.0.0.0", port=porta, threads=8)
