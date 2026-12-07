"""Rotas REST para gestão de contratos."""

import logging

from flask import Blueprint, jsonify, request

from olympus_api.repositories import contratos_repo

logger = logging.getLogger(__name__)

bp = Blueprint("contratos", __name__)


@bp.route("/api/contratos", methods=["GET"])
def listar_contratos():
    try:
        return jsonify({"contratos": contratos_repo.listar()})
    except Exception as e:
        logger.error("Erro ao listar contratos: %s", e)
        return jsonify({"erro": str(e)}), 500


@bp.route("/api/contratos/<int:id>", methods=["GET"])
def buscar_contrato(id):
    try:
        contrato = contratos_repo.buscar_por_id(id)
        if not contrato:
            return jsonify({"erro": "Contrato nao encontrado"}), 404
        return jsonify(contrato)
    except Exception as e:
        logger.error("Erro ao buscar contrato %s: %s", id, e)
        return jsonify({"erro": str(e)}), 500


@bp.route("/api/contratos", methods=["POST"])
def criar_contrato():
    dados = request.json
    if not dados:
        return jsonify({"erro": "Nenhum dado enviado"}), 400

    try:
        novo_id = contratos_repo.criar(
            cliente_nome=dados.get("cliente_nome", ""),
            projeto_nome=dados.get("projeto_nome", ""),
            valor_total=float(dados.get("valor_total", 0.0)),
            status=dados.get("status", "rascunho"),
            dados=dados.get("dados", {}),
        )
        return jsonify({"mensagem": "Contrato salvo com sucesso", "id": novo_id}), 201
    except Exception as e:
        logger.error("Erro ao criar contrato: %s", e)
        return jsonify({"erro": str(e)}), 500


@bp.route("/api/contratos/<int:id>", methods=["PUT"])
def atualizar_contrato(id):
    dados = request.json
    if not dados:
        return jsonify({"erro": "Nenhum dado enviado"}), 400

    try:
        contratos_repo.atualizar(
            contrato_id=id,
            cliente_nome=dados.get("cliente_nome", ""),
            projeto_nome=dados.get("projeto_nome", ""),
            valor_total=float(dados.get("valor_total", 0.0)),
            status=dados.get("status", "rascunho"),
            dados=dados.get("dados", {}),
        )
        return jsonify({"mensagem": "Contrato atualizado com sucesso", "id": id})
    except Exception as e:
        logger.error("Erro ao atualizar contrato %s: %s", id, e)
        return jsonify({"erro": str(e)}), 500


@bp.route("/api/contratos/<int:id>", methods=["DELETE"])
def excluir_contrato(id):
    try:
        contratos_repo.excluir(id)
        return jsonify({"mensagem": "Contrato excluido com sucesso"}), 200
    except Exception as e:
        logger.error("Erro ao excluir contrato %s: %s", id, e)
        return jsonify({"erro": str(e)}), 500
