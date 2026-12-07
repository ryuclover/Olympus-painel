"""Rotas REST para o controle do WhatsApp Autônomo e notificações."""

import logging

from flask import Blueprint, jsonify, request

from olympus_api.core import db
from olympus_api.repositories import fila_whatsapp_repo
from olympus_api.services import whatsapp_bot

logger = logging.getLogger(__name__)
bp = Blueprint("whatsapp_bot", __name__)


@bp.route("/api/whatsapp/status", methods=["GET"])
def status_whatsapp():
    estado = whatsapp_bot.obter_estado()
    estado["whatsapp_admin_notificacao"] = db.obter_config("whatsapp_admin_notificacao") or ""
    estado["total_fila_pendente"] = fila_whatsapp_repo.contar_pendentes()
    return jsonify(estado)


@bp.route("/api/whatsapp/iniciar", methods=["POST"])
def iniciar_whatsapp():
    ok = whatsapp_bot.simular_ou_iniciar_bot()
    return jsonify({"ok": ok, "estado": whatsapp_bot.obter_estado()})


@bp.route("/api/whatsapp/parar", methods=["POST"])
def parar_whatsapp():
    ok = whatsapp_bot.parar_bot()
    return jsonify({"ok": ok, "estado": whatsapp_bot.obter_estado()})


@bp.route("/api/whatsapp/webhook-mensagem", methods=["POST"])
def webhook_mensagem():
    dados = request.json or {}
    telefone = str(dados.get("telefone", "")).strip()
    texto = str(dados.get("texto", "")).strip()

    if not telefone or not texto:
        return jsonify({"erro": "Informe telefone e texto da mensagem"}), 400

    whatsapp_bot.receber_mensagem_webhook(telefone, texto)
    return jsonify({"ok": True, "mensagem": f"Mensagem recebida e colocada no buffer de debounce para {telefone}"})


@bp.route("/api/whatsapp/testar-alerta-admin", methods=["POST"])
def testar_alerta_admin():
    dados = request.json or {}
    telefone = str(dados.get("telefone") or db.obter_config("whatsapp_admin_notificacao") or "").strip()

    if not telefone:
        return jsonify({"erro": "Configure o seu número de WhatsApp de administrador antes de testar"}), 400

    ok = whatsapp_bot.notificar_admin_reuniao(
        lead_nome="Lead Exemplo",
        data_reuniao="2026-10-23",
        horario_reuniao="14:00",
        telefone_cliente="11988887777",
        categoria="Negócio Local",
        cidade="São Paulo",
    )
    return jsonify({
        "ok": ok,
        "mensagem": f"Alerta teste enfileirado para o WhatsApp: {telefone}!",
    })


@bp.route("/api/whatsapp/toggle-envio-automatico", methods=["POST"])
def toggle_envio_automatico():
    dados = request.json or {}
    ativo = bool(dados.get("ativo", False))
    db.salvar_config("whatsapp_envio_automatico", "1" if ativo else "0")
    return jsonify({
        "ok": True,
        "envio_automatico": ativo,
        "mensagem": "Envio automático da fila ATIVADO" if ativo else "Envio automático da fila PAUSADO por segurança.",
    })


@bp.route("/api/whatsapp/limpar-fila", methods=["POST"])
def limpar_fila_whatsapp():
    total = fila_whatsapp_repo.cancelar_pendentes()
    return jsonify({
        "ok": True,
        "canceladas": total,
        "mensagem": f"{total} mensagem(ns) pendente(s) foram canceladas com segurança.",
    })


@bp.route("/api/whatsapp/enviar-mensagem-direta", methods=["POST"])
def enviar_mensagem_direta():
    dados = request.json or {}
    telefone = str(dados.get("telefone") or db.obter_config("whatsapp_admin_notificacao") or "").strip()
    texto = str(dados.get("texto", "")).strip()

    if not telefone or not texto:
        return jsonify({"erro": "Informe telefone e mensagem para envio direto"}), 400

    ok = whatsapp_bot.enfileirar_mensagem(telefone, texto)
    return jsonify({
        "ok": ok,
        "telefone": telefone,
        "mensagem": "Mensagem adicionada com sucesso para envio de teste ao seu WhatsApp.",
    })


@bp.route("/api/whatsapp/simular-interacao", methods=["POST"])
def simular_interacao():
    dados = request.json or {}
    telefone = str(dados.get("telefone") or db.obter_config("whatsapp_admin_notificacao") or "").strip()
    texto = str(dados.get("texto", "")).strip()
    historico = dados.get("historico") or []
    enviar_whatsapp = bool(dados.get("enviar_whatsapp", False))

    if not texto and not historico:
        return jsonify({"erro": "Informe o texto ou histórico da conversa com a IA"}), 400
    if enviar_whatsapp and not telefone:
        return jsonify({"erro": "Informe um telefone ou configure o WhatsApp de notificação para envio real"}), 400

    telefone_efetivo = telefone or "11999998888"
    historico_formatado = []
    if historico:
        for item in historico:
            historico_formatado.append({
                "autor": "lead" if item.get("autor") in ("lead", "usuario", "user") else "bot",
                "texto": item.get("texto", ""),
                "enviada_em": item.get("enviada_em") or "",
            })
    elif texto:
        historico_formatado = [{"autor": "lead", "texto": texto}]

    resultado = whatsapp_bot.processar_resposta_lead_com_ia(
        telefone=telefone_efetivo,
        historico_completo=historico_formatado,
        enfileirar=enviar_whatsapp,
        salvar_reuniao_real=enviar_whatsapp,
    )

    return jsonify({
        "ok": resultado.get("ok", False),
        "telefone_destino": telefone_efetivo,
        "mensagem_lead": texto or (historico[-1]["texto"] if historico else ""),
        "resposta_ia": resultado.get("resposta_sugerida", ""),
        "analise": resultado.get("analise", {}),
        "reuniao_detectada": resultado.get("reuniao_detectada", {}),
        "provedor": resultado.get("provedor", ""),
        "enviado_para_fila": enviar_whatsapp,
    })


@bp.route("/api/whatsapp/gerar-abordagem-alvo", methods=["POST"])
def gerar_abordagem_alvo():
    dados = request.json or {}
    telefone = str(dados.get("telefone", "")).strip()
    nome = str(dados.get("nome", "")).strip()
    categoria = str(dados.get("categoria", "")).strip()

    if not telefone:
        return jsonify({"erro": "Informe o telefone alvo para gerar a abordagem"}), 400

    return jsonify(whatsapp_bot.gerar_abordagem_inicial(telefone, nome, categoria))


@bp.route("/api/whatsapp/iniciar-conversa-alvo", methods=["POST"])
def iniciar_conversa_alvo_endpoint():
    dados = request.json or {}
    telefone = str(dados.get("telefone", "")).strip()
    nome = str(dados.get("nome", "")).strip()
    categoria = str(dados.get("categoria", "")).strip()
    mensagem = str(dados.get("mensagem", "")).strip()

    if not telefone or not mensagem:
        return jsonify({"erro": "Informe o telefone alvo e a mensagem inicial"}), 400

    return jsonify(whatsapp_bot.iniciar_conversa_alvo(telefone, mensagem, nome, categoria))


@bp.route("/api/whatsapp/reiniciar-chat", methods=["POST"])
def endpoint_reiniciar_chat():
    dados = request.json or {}
    telefone = str(dados.get("telefone") or db.obter_config("whatsapp_admin_notificacao") or "").strip()
    if not telefone:
        return jsonify({"erro": "Informe um telefone ou configure o WhatsApp de notificação"}), 400

    reenviar = bool(dados.get("reenviar", True))
    nome = str(dados.get("nome", "Contato")).strip()
    categoria = str(dados.get("categoria", "Negócio Local")).strip()

    resultado = whatsapp_bot.reiniciar_chat_lead(
        telefone=telefone,
        reenviar_abordagem=reenviar,
        nome=nome,
        categoria=categoria,
    )
    return jsonify(resultado)
