"""Rotas do CRM de leads do Google Maps: listagem, funil de status, tags,
observações, geocodificação, fechamento e arquivos."""

import json
import logging
import time as _time
import urllib.parse
import urllib.request
from datetime import date, datetime

from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from core import db
from core.constantes import (
    DIAS_PARA_LEAD_DIFICIL,
    MAX_CARACTERES_OBSERVACOES,
    MAX_CARACTERES_TAGS,
    STATUS_QUE_ENCERRAM_FOLLOWUP,
    STATUS_VALIDOS,
)

logger = logging.getLogger(__name__)

bp = Blueprint("leads", __name__)

LIMITE_PADRAO_LEADS = 30
LIMITE_MAXIMO_LEADS = 1000
SITUACOES_SITE_VALIDAS = {"sem_site", "site_ruim", "site_ok"}

SQL_SCORE = (
    "(MIN(MAX(COALESCE(nota, 0) - 4.0, 0), 1.0) * 40"
    " + MIN(COALESCE(num_avaliacoes, 0), 100) * 0.3"
    " + CASE COALESCE(site_status, '') WHEN 'site_ruim' THEN 22 WHEN 'site_ok' THEN 10 ELSE 30 END)"
)

UPLOAD_FOLDER_PATH = db.get_data_dir() / "uploads"
UPLOAD_FOLDER_PATH.mkdir(parents=True, exist_ok=True)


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


def marcar_lead_dificil(lead_dict):
    lead_dict["lead_dificil"] = calcular_lead_dificil(
        lead_dict.get("status"),
        lead_dict.get("follow_ups_enviados"),
        lead_dict.get("ultimo_followup_em"),
    )
    return lead_dict


def calcular_score(nota, num_avaliacoes, site_status):
    pontos_nota = max(0.0, min((nota or 0) - 4.0, 1.0)) * 40
    pontos_avaliacoes = min(num_avaliacoes or 0, 100) * 0.3
    pontos_site = {"site_ruim": 22, "site_ok": 10}.get(site_status or "", 30)
    return round(pontos_nota + pontos_avaliacoes + pontos_site)


def _enriquecer_lead_para_resposta(lead_dict):
    marcar_lead_dificil(lead_dict)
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


@bp.route("/api/leads")
def listar_leads():
    """Lista os leads com filtros opcionais via query string e paginação limit/offset."""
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
    desde = request.args.get("desde", "").strip()

    try:
        limit = int(request.args.get("limit", LIMITE_PADRAO_LEADS))
    except ValueError:
        return jsonify({"erro": "limit inválido"}), 400
    limit = max(1, min(limit, LIMITE_MAXIMO_LEADS))

    try:
        offset = int(request.args.get("offset", 0))
    except ValueError:
        return jsonify({"erro": "offset inválido"}), 400
    offset = max(0, offset)

    condicoes = []
    parametros = []

    if status:
        if status == "em_andamento":
            condicoes.append("status IN ('contatado', 'respondeu', 'qualificado')")
        else:
            condicoes.append("status = ?")
            parametros.append(status)
    else:
        condicoes.append("status != 'ignorado'")
    if nicho:
        condicoes.append("nicho = ?")
        parametros.append(nicho)
    if nota_min_bruta:
        try:
            nota_min = float(nota_min_bruta)
        except ValueError:
            return jsonify({"erro": f"nota_min inválida: {nota_min_bruta}"}), 400
        condicoes.append("nota >= ?")
        parametros.append(nota_min)
    if busca_texto:
        condicoes.append("(nome LIKE ? OR endereco LIKE ?)")
        parametros.extend([f"%{busca_texto}%", f"%{busca_texto}%"])
    if site_status_filtro:
        condicoes.append("site_status = ?")
        parametros.append(site_status_filtro)
    if followup_filtro == "vencido":
        condicoes.append("proximo_followup IS NOT NULL AND proximo_followup <= ?")
        parametros.append(date.today().isoformat())

    whatsapp_filtro = request.args.get("whatsapp", "")
    if whatsapp_filtro == "com":
        condicoes.append("tem_whatsapp = 1")
    elif whatsapp_filtro == "sem":
        condicoes.append("tem_whatsapp = 0")

    if desde:
        desde_limpo = desde.replace("T", " ")[:19]
        condicoes.append("atualizado_em >= ?")
        parametros.append(desde_limpo)

    sql = "SELECT * FROM leads"
    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)
    if ordenar == "score":
        sql += f" ORDER BY {SQL_SCORE} DESC, nota DESC"
    elif followup_filtro == "vencido":
        sql += " ORDER BY proximo_followup ASC"
    else:
        sql += " ORDER BY visto_em DESC, nota DESC"
    sql += " LIMIT ? OFFSET ?"
    parametros_com_paginacao = [*parametros, limit + 1, offset]

    if not db.CAMINHO_BANCO.exists():
        return jsonify({"leads": [], "total": 0, "tem_mais": False})

    conexao = db.conectar()
    try:
        sql_count = "SELECT COUNT(*) FROM leads"
        if condicoes:
            sql_count += " WHERE " + " AND ".join(condicoes)
        total_real = conexao.execute(sql_count, parametros).fetchone()[0]
        linhas = conexao.execute(sql, parametros_com_paginacao).fetchall()
    finally:
        conexao.close()

    tem_mais = len(linhas) > limit
    linhas = linhas[:limit]

    return jsonify({
        "leads": [_enriquecer_lead_para_resposta(db.linha_para_dict(linha)) for linha in linhas],
        "total": total_real,
        "tem_mais": tem_mais,
        "offset": offset,
        "limit": limit,
    })


@bp.route("/api/nichos")
def listar_nichos():
    """Lista os valores distintos de nicho cadastrados."""
    if not db.CAMINHO_BANCO.exists():
        return jsonify([])

    conexao = db.conectar()
    try:
        linhas = conexao.execute(
            "SELECT DISTINCT nicho FROM leads WHERE nicho IS NOT NULL AND nicho != '' ORDER BY nicho"
        ).fetchall()
    finally:
        conexao.close()

    return jsonify([linha["nicho"] for linha in linhas])


@bp.route("/api/leads/<place_id>")
def obter_lead(place_id):
    conexao = db.conectar()
    try:
        linha = conexao.execute("SELECT * FROM leads WHERE place_id = ?", (place_id,)).fetchone()
    finally:
        conexao.close()

    if not linha:
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify(_enriquecer_lead_para_resposta(dict(linha)))


@bp.route("/api/leads/<place_id>", methods=["DELETE"])
def excluir_lead_definitivamente(place_id):
    """Exclui definitivamente um lead que já esteja marcado como 'ignorado'."""
    conexao = db.conectar()
    try:
        lead = conexao.execute(
            "SELECT status FROM leads WHERE place_id = ?", (place_id,)
        ).fetchone()
        if lead is None:
            return jsonify({"erro": "lead não encontrado"}), 404
        if lead["status"] != "ignorado":
            return jsonify({"erro": "só é possível excluir definitivamente leads já ignorados"}), 400

        conexao.execute("DELETE FROM historico_status WHERE place_id = ?", (place_id,))
        conexao.execute("DELETE FROM leads WHERE place_id = ?", (place_id,))
        conexao.commit()
    finally:
        conexao.close()

    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/status", methods=["POST"])
def atualizar_status(place_id):
    novo_status = (request.json or {}).get("status", "").strip()
    if novo_status not in STATUS_VALIDOS:
        return jsonify({"erro": f"status inválido: {novo_status}"}), 400

    agora = datetime.now().isoformat(timespec="seconds")
    conexao = db.conectar()
    try:
        lead_atual = conexao.execute("SELECT status FROM leads WHERE place_id = ?", (place_id,)).fetchone()
        if lead_atual is None:
            return jsonify({"erro": "lead não encontrado (pode ter sido excluído)"}), 404

        if novo_status in STATUS_QUE_ENCERRAM_FOLLOWUP:
            conexao.execute(
                "UPDATE leads SET status = ?, proximo_followup = NULL, atualizado_em = ? WHERE place_id = ?",
                (novo_status, agora, place_id),
            )
        else:
            conexao.execute(
                "UPDATE leads SET status = ?, atualizado_em = ? WHERE place_id = ?",
                (novo_status, agora, place_id),
            )
        conexao.execute(
            "INSERT INTO historico_status (place_id, status_anterior, status_novo, alterado_em) VALUES (?, ?, ?, ?)",
            (place_id, lead_atual["status"], novo_status, agora),
        )
        conexao.commit()
    finally:
        conexao.close()

    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/historico")
def historico_lead(place_id):
    conexao = db.conectar()
    try:
        linhas = conexao.execute(
            "SELECT status_anterior, status_novo, alterado_em FROM historico_status "
            "WHERE place_id = ? ORDER BY alterado_em DESC",
            (place_id,),
        ).fetchall()
    finally:
        conexao.close()

    return jsonify([db.linha_para_dict(linha) for linha in linhas])


@bp.route("/api/leads/<place_id>/ignorar", methods=["POST"])
def ignorar_lead(place_id):
    conexao = db.conectar()
    try:
        cursor = conexao.execute(
            "UPDATE leads SET status = 'ignorado', proximo_followup = NULL, atualizado_em = ? WHERE place_id = ?",
            (datetime.now().isoformat(timespec="seconds"), place_id),
        )
        conexao.commit()
        if cursor.rowcount == 0:
            return jsonify({"erro": "lead não encontrado"}), 404
    finally:
        conexao.close()

    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/observacoes", methods=["POST"])
def atualizar_observacoes(place_id):
    texto = str((request.json or {}).get("observacoes", ""))
    if len(texto) > MAX_CARACTERES_OBSERVACOES:
        return jsonify({"erro": f"observações muito longas (máximo {MAX_CARACTERES_OBSERVACOES} caracteres)"}), 400

    conexao = db.conectar()
    try:
        cursor = conexao.execute(
            "UPDATE leads SET observacoes = ?, atualizado_em = ? WHERE place_id = ?",
            (texto, datetime.now().isoformat(timespec="seconds"), place_id),
        )
        conexao.commit()
        if cursor.rowcount == 0:
            return jsonify({"erro": "lead não encontrado"}), 404
    finally:
        conexao.close()

    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/tags", methods=["POST"])
def atualizar_tags(place_id):
    tags = str((request.json or {}).get("tags", ""))
    if len(tags) > MAX_CARACTERES_TAGS:
        return jsonify({"erro": f"tags muito longas (máximo {MAX_CARACTERES_TAGS} caracteres)"}), 400

    conexao = db.conectar()
    try:
        cursor = conexao.execute(
            "UPDATE leads SET tags = ?, atualizado_em = ? WHERE place_id = ?",
            (tags, datetime.now().isoformat(timespec="seconds"), place_id),
        )
        conexao.commit()
        if cursor.rowcount == 0:
            return jsonify({"erro": "lead não encontrado"}), 404
    finally:
        conexao.close()

    return jsonify({"ok": True})


def _geocodificar_endereco(endereco: str) -> tuple[float, float]:
    """Geocodifica um endereço usando Nominatim (OpenStreetMap)."""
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
    """Geocodifica em batch todos os leads sem lat/lng usando Nominatim (OSM)."""
    conexao = db.conectar()
    try:
        sem_coords = conexao.execute(
            "SELECT place_id, endereco, cidade, estado FROM leads "
            "WHERE lat IS NULL OR lat = 0 OR lng IS NULL OR lng = 0"
        ).fetchall()
    finally:
        conexao.close()

    atualizados = 0
    for row in sem_coords:
        endereco = " ".join(filter(None, [row["endereco"], row["cidade"], row["estado"]]))
        if not endereco.strip():
            continue
        lat, lng = _geocodificar_endereco(endereco)
        if lat == 0.0 and lng == 0.0:
            continue
        conexao = db.conectar()
        try:
            conexao.execute(
                "UPDATE leads SET lat = ?, lng = ? WHERE place_id = ?",
                (lat, lng, row["place_id"]),
            )
            conexao.commit()
            atualizados += 1
        finally:
            conexao.close()
        _time.sleep(1.1)

    return jsonify({"ok": True, "atualizados": atualizados, "total": len(sem_coords)})


@bp.route("/api/leads/<place_id>/fechamento", methods=["GET", "POST"])
def fechamento_lead(place_id):
    if request.method == "GET":
        conexao = db.conectar()
        try:
            lead = conexao.execute(
                "SELECT valor_fechado, data_fechamento, notas_fechamento FROM leads WHERE place_id = ?",
                (place_id,),
            ).fetchone()
            if not lead:
                return jsonify({"erro": "lead não encontrado"}), 404
            lead_dict = dict(lead)

            linhas = conexao.execute(
                "SELECT id, tipo, nome_arquivo, nome_original, criado_em FROM arquivos_lead WHERE place_id = ? ORDER BY criado_em DESC",
                (place_id,),
            ).fetchall()
        finally:
            conexao.close()

        arquivos = []
        for l in linhas:
            d = dict(l)
            d["url"] = f"/uploads/{d['nome_arquivo']}"
            d.setdefault("nome_original", d["nome_arquivo"])
            arquivos.append(d)

        return jsonify({
            "valor_fechado": lead_dict.get("valor_fechado") or 0,
            "data_fechamento": lead_dict.get("data_fechamento"),
            "notas_fechamento": lead_dict.get("notas_fechamento"),
            "arquivos": arquivos,
        })

    dados = request.get_json() or {}
    agora = datetime.now().isoformat(timespec="seconds")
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

    atualizacoes["atualizado_em"] = agora
    set_clause = ", ".join(f"{k} = ?" for k in atualizacoes)
    valores = list(atualizacoes.values()) + [place_id]

    conexao = db.conectar()
    try:
        rowcount = conexao.execute(
            f"UPDATE leads SET {set_clause} WHERE place_id = ?", valores
        ).rowcount
        conexao.commit()
    finally:
        conexao.close()

    if rowcount == 0:
        return jsonify({"erro": "lead não encontrado"}), 404
    return jsonify({"ok": True})


@bp.route("/api/leads/<place_id>/arquivos", methods=["GET"])
def listar_arquivos(place_id):
    tipo = request.args.get("tipo", "").strip()
    conexao = db.conectar()
    try:
        if tipo:
            linhas = conexao.execute(
                "SELECT id, tipo, nome_arquivo, nome_original, criado_em FROM arquivos_lead WHERE place_id = ? AND tipo = ? ORDER BY criado_em DESC",
                (place_id, tipo),
            ).fetchall()
        else:
            linhas = conexao.execute(
                "SELECT id, tipo, nome_arquivo, nome_original, criado_em FROM arquivos_lead WHERE place_id = ? ORDER BY criado_em DESC",
                (place_id,),
            ).fetchall()
    finally:
        conexao.close()

    arquivos = []
    for l in linhas:
        d = dict(l)
        d["url"] = f"/uploads/{d['nome_arquivo']}"
        d.setdefault("nome_original", d["nome_arquivo"])
        arquivos.append(d)
    return jsonify({"arquivos": arquivos})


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
    caminho_destino = str(UPLOAD_FOLDER_PATH / safe_name)
    arquivo.save(caminho_destino)

    agora = datetime.now().isoformat(timespec="seconds")
    conexao = db.conectar()
    try:
        cursor = conexao.execute(
            "INSERT INTO arquivos_lead (place_id, tipo, nome_arquivo, nome_original, criado_em) VALUES (?, ?, ?, ?, ?)",
            (place_id, tipo, safe_name, nome_original, agora),
        )
        conexao.commit()
        arquivo_id = cursor.lastrowid
    finally:
        conexao.close()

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
    conexao = db.conectar()
    try:
        arquivo = conexao.execute(
            "SELECT nome_arquivo FROM arquivos_lead WHERE id = ?",
            (id_arquivo,),
        ).fetchone()
        if not arquivo:
            return jsonify({"erro": "arquivo não encontrado"}), 404

        caminho = UPLOAD_FOLDER_PATH / arquivo["nome_arquivo"]
        conexao.execute("DELETE FROM arquivos_lead WHERE id = ?", (id_arquivo,))
        conexao.commit()
    finally:
        conexao.close()

    try:
        caminho.unlink(missing_ok=True)
    except Exception:
        pass
    return jsonify({"ok": True})
