"""Rotas REST para templates de mensagem WhatsApp."""

from flask import Blueprint, jsonify, request

from olympus_api.repositories import templates_repo

bp = Blueprint("rotas_templates", __name__)


@bp.route("/api/templates", methods=["GET"])
def listar_templates():
    return jsonify(templates_repo.listar())


@bp.route("/api/templates", methods=["POST"])
def criar_template():
    dados = request.json or {}
    titulo = dados.get("titulo", "").strip()
    mensagem = dados.get("mensagem", "").strip()

    if not titulo or not mensagem:
        return jsonify({"erro": "Título e mensagem são obrigatórios"}), 400

    template_id = templates_repo.criar(titulo, mensagem)
    return jsonify({"id": template_id, "ok": True})


@bp.route("/api/templates/<int:template_id>", methods=["PUT"])
def atualizar_template(template_id):
    dados = request.json or {}
    titulo = dados.get("titulo", "").strip()
    mensagem = dados.get("mensagem", "").strip()

    if not titulo or not mensagem:
        return jsonify({"erro": "Título e mensagem são obrigatórios"}), 400

    templates_repo.atualizar(template_id, titulo, mensagem)
    return jsonify({"ok": True})


@bp.route("/api/templates/<int:template_id>", methods=["DELETE"])
def deletar_template(template_id):
    templates_repo.excluir(template_id)
    return jsonify({"ok": True})


@bp.route("/api/templates/<int:template_id>/padrao", methods=["POST"])
def set_padrao(template_id):
    templates_repo.definir_padrao(template_id)
    return jsonify({"ok": True})
