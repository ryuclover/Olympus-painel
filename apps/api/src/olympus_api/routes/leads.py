"""Rotas REST do CRM de leads: listagem, status, tags, observações, geocodificação, fechamento e arquivos."""

import json
import logging
import time as _time
import urllib.parse
import urllib.request
from datetime import datetime

from flask import Blueprint, current_app, jsonify, request
from werkzeug.utils import secure_filename

from olympus_api.core import db
from olympus_api.core.constants import (
    DIAS_PARA_LEAD_DIFICIL,
    MAX_CARACTERES_OBSERVACOES,
    MAX_CARACTERES_TAGS,
    STATUS_VALIDOS,
)
from olympus_api.repositories import leads_repo

logger = logging.getLogger(__name__)

bp = Blueprint("leads", __name__)

LIMITE_PADRAO_LEADS = 30
LIMITE_MAXIMO_LEADS = 1000
SITUACOES_SITE_VALIDAS = {"sem_site", "site_ruim", "site_ok"}


def _upload_folder():
    folder = current_app.config.get("UPLOAD_FOLDER") or (db.get_data_dir() / "uploads")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def calcular_lead_dificil(status, follow_ups_enviados, ultimo_followup_em):
    if status not in ("novo", "contatado"):
        return False
    if not follow_ups_enviados or not ultimo_followup_em:
        return False
    try:
        ultimo = datetime.fromisoformat(ultimo_followup_em)
    except ValueError:
        return False
    return (datetime.now() - ultimo).days > DIAS_PARA_LEAD_DIFICIL


def calcular_score(nota, num_avaliacoes, site_status):
    pontos_nota = max(0.0, min((nota or 0) - 4.0, 1.0)) * 40
    pontos_avaliacoes = min(num_avaliacoes or 0, 100) * 0.3
    pontos_site = {"site_ruim": 22, "site_ok": 10}.get(site_status or "", 30)
    return round(pontos_nota + pontos_avaliacoes + pontos_site)


def _enriquecer_lead_para_resposta(lead_dict: dict) -> dict:
    lead_dict["lead_dificil"] = calcular_lead_dificil(
        lead_dict.get("status"),
        lead_dict.get("follow_ups_enviados"),
        lead_dict.get("ultimo_followup_em"),
    )
    lead_dict["score"] = calcular_score(
        lead_dict.get("nota"), lead_dict.get("num_avaliacoes"), lead_dict.get("site_status")
    )
    try:
        lead_dict["site_checklist"] = (
            json.loads(lead_dict["site_checklist"]) if lead_dict.get("site_checklist") else None
        )
    except (TypeError, ValueError):
        lead_dict["site_checklist"] = None
    return lead_dict


def _arquivos_com_url(linhas: list[dict]) -> list[dict]:
    arquivos = []
    for d in linhas:
        item = dict(d)
        item["url"] = f"/uploads/{item['nome_arquivo']}"
        item.setdefault("nome_original", item["nome_arquivo"])
        arquivos.append(item)
    return arquivos


@bp.route("/api/leads")
def listar_leads():
    status = request.args.get("status", "").strip()
    nicho = request.args.get("nicho", "").strip()
    nota_min_bruta = request.args.get("nota_min", "").strip()
    busca_texto = request.args.get("busca", "").strip()
    ordenar = request.args.get("ordenar", "").strip()
    if ordenar not in ("", "score"):
        return jsonify({"erro": f"ordenar inválido: {ordenar} (use 'score' ou omita)"}), 400

    site_status_filtro = request.args.get("site_status", "").strip()
    if site_status_filtro and site_status_filtro not in SITUACOES_SITE_VALIDAS:
        return jsonify({"erro": f"site_status inválido: {site_status_filtro}"}), 400

    followup_filtro = request.args.get("followup", "").strip()
    if followup_filtro not in ("", "vencido"):
        return jsonify({"erro": f"followup inválido: {followup_filtro} (use 'vencido' ou omita)"}), 400

    nota_min: float | None = None
    if nota_min_bruta:
        try:
            nota_min = float(nota_min_bruta)
        except ValueError:
            return jsonify({"erro": f"nota_min inválida: {nota_min_bruta}"}), 400

    try:
        limit = max(1, min(int(request.args.get("limit", LIMITE_PADRAO_LEADS)), LIMITE_MAXIMO_LEADS))
    except ValueError:
        return jsonify({"erro": "limit inválido"}), 400

    try:
        offset = max(0, int(request.args.get("offset", 0)))
    except ValueError:
        return jsonify({"erro": "offset inválido"}), 400

    linhas, total_real, tem_mais = leads_repo.listar_leads(
        status=status,
        nicho=nicho,
        nota_min=nota_min,
        busca_texto=busca_texto,
        ordenar=ordenar,
        site_status_filtro=site_status_filtro,
        followup_filtro=followup_filtro,
        whatsapp_filtro=request.args.get("whatsapp", ""),
        desde=request.args.get("desde", "").strip(),
        limit=limit,
        offset=offset,
    )

    return jsonify({
        "leads": [_enriquecer_lead_para_resposta(linha) for linha in linhas],
        "total": total_real,
        "tem_mais": tem_mais,
        "offset": offset,
        "limit": limit,
    })


@bp.route("/api/nichos")
def listar_nichos():
    return jsonify(leads_repo.listar_nichos())


@bp.route("/api/leads/<place_id>")
def obter_lead(place_id):
    linha = leads_repo.obter_por_id(place_id)
    if not linha:
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify(_enriquecer_lead_para_resposta(linha))


@bp.route("/api/leads/<place_id>", methods=["DELETE"])
def excluir_lead_definitivamente(place_id):
    ok, motivo = leads_repo.excluir_ignorado(place_id)
    if not ok:
        if motivo == "not_ignored":
            return jsonify({"erro": "só é possível excluir definitivamente leads já ignorados"}), 400
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/status", methods=["POST"])
def atualizar_status(place_id):
    novo_status = (request.json or {}).get("status", "").strip()
    if novo_status not in STATUS_VALIDOS:
        return jsonify({"erro": f"status inválido: {novo_status}"}), 400

    if not leads_repo.atualizar_status(place_id, novo_status):
        return jsonify({"erro": "lead não encontrado (pode ter sido excluído)"}), 404
    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/historico")
def historico_lead(place_id):
    return jsonify(leads_repo.obter_historico(place_id))


@bp.route("/api/leads/<place_id>/ignorar", methods=["POST"])
def ignorar_lead(place_id):
    if not leads_repo.ignorar_lead(place_id):
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/observacoes", methods=["POST"])
def atualizar_observacoes(place_id):
    texto = str((request.json or {}).get("observacoes", ""))
    if len(texto) > MAX_CARACTERES_OBSERVACOES:
        return jsonify({"erro": f"observações muito longas (máximo {MAX_CARACTERES_OBSERVACOES} caracteres)"}), 400

    if not leads_repo.atualizar_observacoes(place_id, texto):
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/tags", methods=["POST"])
def atualizar_tags(place_id):
    tags = str((request.json or {}).get("tags", ""))
    if len(tags) > MAX_CARACTERES_TAGS:
        return jsonify({"erro": f"tags muito longas (máximo {MAX_CARACTERES_TAGS} caracteres)"}), 400

    if not leads_repo.atualizar_tags(place_id, tags):
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify({"ok": True})


def _geocodificar_endereco(endereco: str) -> tuple[float, float]:
    try:
        url = (
            "https://nominatim.openstreetmap.org/search"
            f"?q={urllib.parse.quote(endereco)}&format=json&limit=1&countrycodes=br"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "OlympusPainel/1.0"})
        resp = urllib.request.urlopen(req, timeout=6)
        data = json.loads(resp.read())
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        pass
    return 0.0, 0.0


@bp.route("/api/leads/geocodificar", methods=["POST"])
def geocodificar_sem_coords():
    sem_coords = leads_repo.listar_sem_coordenadas()
    atualizados = 0
    for row in sem_coords:
        endereco = " ".join(filter(None, [row["endereco"], row["cidade"], row["estado"]]))
        if not endereco.strip():
            continue
        lat, lng = _geocodificar_endereco(endereco)
        if lat == 0.0 and lng == 0.0:
            continue
        leads_repo.atualizar_coordenadas(row["place_id"], lat, lng)
        atualizados += 1
        _time.sleep(1.1)

    return jsonify({"ok": True, "atualizados": atualizados, "total": len(sem_coords)})


@bp.route("/api/leads/<place_id>/fechamento", methods=["GET", "POST"])
def fechamento_lead(place_id):
    if request.method == "GET":
        res = leads_repo.obter_fechamento(place_id)
        if not res:
            return jsonify({"erro": "lead não encontrado"}), 404
        lead_dict = res["lead"]
        return jsonify({
            "valor_fechado": lead_dict.get("valor_fechado") or 0,
            "data_fechamento": lead_dict.get("data_fechamento"),
            "notas_fechamento": lead_dict.get("notas_fechamento"),
            "arquivos": _arquivos_com_url(res["arquivos"]),
        })

    dados = request.get_json() or {}
    atualizacoes = {}
    if "valor_fechado" in dados:
        try:
            atualizacoes["valor_fechado"] = float(dados["valor_fechado"])
        except (TypeError, ValueError):
            return jsonify({"erro": "valor_fechado inválido"}), 400
    if "data_fechamento" in dados:
        atualizacoes["data_fechamento"] = dados["data_fechamento"] or None
    if "notas_fechamento" in dados:
        txt = dados["notas_fechamento"]
        atualizacoes["notas_fechamento"] = str(txt)[:2000] if txt else None

    if not atualizacoes:
        return jsonify({"erro": "nenhum campo enviado"}), 400

    if not leads_repo.salvar_fechamento(place_id, atualizacoes):
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/arquivos", methods=["GET"])
def listar_arquivos(place_id):
    tipo = request.args.get("tipo", "").strip()
    linhas = leads_repo.listar_arquivos(place_id, tipo=tipo)
    return jsonify({"arquivos": _arquivos_com_url(linhas)})


@bp.route("/api/leads/<place_id>/arquivos", methods=["POST"])
def upload_arquivo(place_id):
    tipo = request.form.get("tipo")
    if tipo not in ("contrato", "print"):
        return jsonify({"erro": "tipo inválido (deve ser 'contrato' ou 'print')"}), 400

    if "arquivo" not in request.files:
        return jsonify({"erro": "nenhum arquivo enviado"}), 400

    arquivo = request.files["arquivo"]
    if not arquivo.filename:
        return jsonify({"erro": "nome de arquivo vazio"}), 400

    nome_original = arquivo.filename
    ts = int(datetime.now().timestamp())
    safe_name = f"{place_id}_{ts}_{secure_filename(nome_original)}"
    arquivo.save(str(_upload_folder() / safe_name))

    arquivo_id, agora = leads_repo.registrar_arquivo(place_id, tipo, safe_name, nome_original)
    return jsonify({
        "ok": True,
        "id": arquivo_id,
        "tipo": tipo,
        "nome_arquivo": safe_name,
        "nome_original": nome_original,
        "url": f"/uploads/{safe_name}",
        "criado_em": agora,
    })


@bp.route("/api/leads/arquivos/<int:id_arquivo>", methods=["DELETE"])
def excluir_arquivo(id_arquivo):
    nome_arquivo = leads_repo.excluir_arquivo(id_arquivo)
    if not nome_arquivo:
        return jsonify({"erro": "arquivo não encontrado"}), 404

    try:
        (_upload_folder() / nome_arquivo).unlink(missing_ok=True)
    except Exception:
        pass
    return jsonify({"ok": True})
