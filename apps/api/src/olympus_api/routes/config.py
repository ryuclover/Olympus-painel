"""Rotas de configuração (chaves de IA e teste de conexão)."""

from flask import Blueprint, jsonify, request

from olympus_api.core import db
from olympus_api.services import ia

bp = Blueprint("config", __name__)

LINKS_OBTER_CHAVE = {
    "gemini": "https://aistudio.google.com/apikey",
    "groq": "https://console.groq.com/keys",
    "nvidia": "https://build.nvidia.com",
    "pagespeed": "https://developers.google.com/speed/docs/insights/v5/get-started",
    "places": "https://console.cloud.google.com/apis/credentials",
}


def mascarar_chave(valor):
    if not valor:
        return None
    if len(valor) <= 4:
        return "•" * len(valor)
    return "•" * 8 + valor[-4:]


@bp.route("/api/configuracoes")
def listar_configuracoes():
    resposta = {}
    for chave in db.CHAVES_CONFIG_VALIDAS:
        valor = db.obter_config(chave)
        e_secreta = chave in db.CHAVES_SECRETAS
        resposta[chave] = {
            "configurada": bool(valor),
            "valor": valor if not e_secreta else None,
            "mascarada": mascarar_chave(valor) if e_secreta else valor,
            "link_obter_chave": LINKS_OBTER_CHAVE.get(chave),
        }
    return jsonify(resposta)


@bp.route("/api/configuracoes", methods=["POST"])
def atualizar_configuracao():
    dados = request.json or {}
    chave = dados.get("chave", "")
    valor = str(dados.get("valor", "")).strip()

    if chave not in db.CHAVES_CONFIG_VALIDAS:
        return jsonify({"erro": f"chave inválida. Use uma de: {', '.join(db.CHAVES_CONFIG_VALIDAS)}"}), 400

    e_secreta = chave in db.CHAVES_SECRETAS
    if e_secreta and not valor:
        return jsonify({"erro": "informe um valor para a chave de API"}), 400

    db.salvar_config(chave, valor)
    return jsonify({
        "ok": True,
        "mascarada": mascarar_chave(valor) if e_secreta else valor,
        "valor": valor if not e_secreta else None,
    })


@bp.route("/api/configuracoes/testar-nvidia", methods=["POST"])
def testar_nvidia_endpoint():
    dados = request.json or {}
    chave = dados.get("chave")
    modelo = dados.get("modelo")

    ok, resultado = ia.testar_conexao_nvidia(chave_api=chave, modelo=modelo)
    if not ok:
        return jsonify({"ok": False, "erro": str(resultado)}), 400

    return jsonify({"ok": True, "dados": resultado})
