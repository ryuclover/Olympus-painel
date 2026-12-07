"""Rotas REST de fila inteligente e disparo anti-banimento de WhatsApp."""

import logging
import random
import re
from datetime import datetime

from flask import Blueprint, jsonify, request

from olympus_api.repositories import fila_whatsapp_repo

bp = Blueprint("rotas_disparo_whatsapp", __name__)
logger = logging.getLogger(__name__)


def processar_spintax(texto: str) -> str:
    if not texto:
        return ""
    padrao = re.compile(r"\{([^{}]+)\}")
    while padrao.search(texto):
        texto = padrao.sub(lambda m: random.choice(m.group(1).split("|")), texto)
    return texto


def personalizar_mensagem(template: str, lead: dict) -> str:
    msg = template
    nome = lead.get("nome") or lead.get("empresa") or "Empresa"
    primeiro_nome = nome.split()[0] if nome else "amigo(a)"
    cidade = lead.get("cidade") or ""
    categoria = lead.get("categoria") or "negócio"

    msg = msg.replace("{nome}", nome)
    msg = msg.replace("{primeiro_nome}", primeiro_nome)
    msg = msg.replace("{cidade}", cidade)
    msg = msg.replace("{categoria}", categoria)

    return processar_spintax(msg)


@bp.route("/api/whatsapp/fila", methods=["GET"])
def listar_fila():
    itens, stats = fila_whatsapp_repo.listar_fila()
    stats["worker_rodando"] = False
    stats["worker_pausado"] = False
    return jsonify({"itens": itens, "stats": stats})


@bp.route("/api/whatsapp/fila/adicionar", methods=["POST"])
def adicionar_fila():
    dados = request.json or {}
    leads = dados.get("leads", [])
    template_mensagem = dados.get("mensagem", "Olá {primeiro_nome}, vi sua empresa no Google e gostaria de conversar.")
    delay_min = int(dados.get("delay_min_segundos", 25))
    delay_max = int(dados.get("delay_max_segundos", 60))

    if not leads:
        return jsonify({"erro": "Nenhum lead selecionado"}), 400

    agora = datetime.now()
    segundos_acumulados = 0
    lote: list[tuple[str, str, str, str, str]] = []

    for l in leads:
        tel_limpo = re.sub(r"\D", "", (l.get("telefone") or "").strip())
        if not tel_limpo:
            continue
        lead_id = l.get("id") or l.get("place_id") or tel_limpo
        nome = l.get("nome") or l.get("empresa") or "Empresa"
        msg_final = personalizar_mensagem(template_mensagem, l)
        segundos_acumulados += random.randint(delay_min, delay_max)
        data_agendada = datetime.fromtimestamp(agora.timestamp() + segundos_acumulados).isoformat(timespec="seconds")
        lote.append((str(lead_id), nome, tel_limpo, msg_final, data_agendada))

    inseridos = fila_whatsapp_repo.inserir_lote(lote)
    return jsonify({
        "ok": True,
        "inseridos": inseridos,
        "tempo_total_estimado_minutos": round(segundos_acumulados / 60, 1),
    })


@bp.route("/api/whatsapp/fila/limpar", methods=["POST"])
def limpar_fila():
    dados = request.json or {}
    apenas_concluidos = bool(dados.get("apenas_concluidos", False))
    fila_whatsapp_repo.limpar(apenas_concluidos=apenas_concluidos)
    return jsonify({"ok": True})


@bp.route("/api/whatsapp/fila/<int:item_id>/status", methods=["POST"])
def atualizar_status_item(item_id):
    dados = request.json or {}
    novo_status = dados.get("status")
    erro = dados.get("erro")

    if novo_status not in ("pendente", "enviado", "falha", "cancelado"):
        return jsonify({"erro": "Status inválido"}), 400

    fila_whatsapp_repo.atualizar_status(item_id, novo_status, erro=erro)
    return jsonify({"ok": True})
