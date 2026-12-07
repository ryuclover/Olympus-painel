"""Application Factory da API REST Olympus Painel."""

import logging
import traceback

from dotenv import load_dotenv
from flask import Flask, redirect, send_from_directory
from flask_cors import CORS

from olympus_api.config import API_DIR, Settings
from olympus_api.core import db


def create_app(settings: Settings | None = None) -> Flask:
    """Cria e configura a instância Flask sem side-effects globais no import."""
    load_dotenv(API_DIR / ".env")
    cfg = settings or Settings()

    if cfg.db_path is not None:
        db.configurar_banco(cfg.db_path)

    upload_folder = db.get_data_dir() / "uploads"
    upload_folder.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=getattr(logging, cfg.log_level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    from olympus_api.core import log_store  # noqa: F401 - ativa o MemoryLogHandler
    from olympus_api.routes import register_blueprints

    logger = logging.getLogger(__name__)

    app = Flask(__name__)
    app.config["OLYMPUS_DEBUG"] = cfg.debug
    app.config["UPLOAD_FOLDER"] = upload_folder
    CORS(app, origins=cfg.cors_origins)
    register_blueprints(app)

    @app.errorhandler(Exception)
    def erro_generico(e):
        trace = traceback.format_exc()
        logger.error("Erro interno (na rota): %s\n%s", e, trace)
        payload = {"erro": "Erro interno do servidor"}
        if cfg.debug:
            payload["traceback"] = trace
        return payload, 500

    @app.route("/uploads/<path:filename>")
    def serve_upload(filename):
        return send_from_directory(upload_folder, filename)

    @app.route("/admin")
    def redirect_admin():
        return redirect("/admin/")

    @app.route("/admin/", defaults={"path": ""})
    @app.route("/admin/<path:path>")
    def serve_admin(path):
        if cfg.admin_dist.exists():
            arquivo = cfg.admin_dist / path
            if path and arquivo.is_file():
                return send_from_directory(cfg.admin_dist, path)
            return send_from_directory(cfg.admin_dist, "index.html")
        return {"erro": "Painel admin não compilado"}, 404

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_painel(path):
        if path.startswith("api/") or path.startswith("uploads/"):
            return {"erro": "Rota não encontrada"}, 404
        if cfg.frontend_dist.exists():
            arquivo = cfg.frontend_dist / path
            if path and arquivo.is_file():
                return send_from_directory(cfg.frontend_dist, path)
            return send_from_directory(cfg.frontend_dist, "index.html")
        return {"status": "Olympus API online", "versao": "1.8.0"}

    with db.session() as conn:
        db.preparar_banco(conn)
    logger.info("Banco preparado.")

    return app
