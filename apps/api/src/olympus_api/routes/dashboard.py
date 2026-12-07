"""Rotas REST de métricas do dashboard."""

from flask import Blueprint, jsonify

from olympus_api.repositories import dashboard_repo

bp = Blueprint("dashboard", __name__)


@bp.route("/api/dashboard/metrics", methods=["GET"])
def obter_metricas():
    return jsonify(dashboard_repo.obter_metricas())
