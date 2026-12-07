"""Repositório SQL para leads, histórico de status, fechamento e arquivos."""

from datetime import date, datetime

from olympus_api.core import db
from olympus_api.core.constants import STATUS_QUE_ENCERRAM_FOLLOWUP

SQL_SCORE = (
    "(MIN(MAX(COALESCE(nota, 0) - 4.0, 0), 1.0) * 40"
    " + MIN(COALESCE(num_avaliacoes, 0), 100) * 0.3"
    " + CASE COALESCE(site_status, '') WHEN 'site_ruim' THEN 22 WHEN 'site_ok' THEN 10 ELSE 30 END)"
)


def listar_leads(
    *,
    status: str = "",
    nicho: str = "",
    nota_min: float | None = None,
    busca_texto: str = "",
    ordenar: str = "",
    site_status_filtro: str = "",
    followup_filtro: str = "",
    whatsapp_filtro: str = "",
    desde: str = "",
    limit: int = 30,
    offset: int = 0,
) -> tuple[list[dict], int, bool]:
    if not db.CAMINHO_BANCO.exists():
        return [], 0, False

    condicoes = []
    parametros: list[object] = []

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
    if nota_min is not None:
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
    if whatsapp_filtro == "com":
        condicoes.append("tem_whatsapp = 1")
    elif whatsapp_filtro == "sem":
        condicoes.append("tem_whatsapp = 0")
    if desde:
        condicoes.append("atualizado_em >= ?")
        parametros.append(desde.replace("T", " ")[:19])

    sql = "SELECT * FROM leads"
    sql_count = "SELECT COUNT(*) FROM leads"
    if condicoes:
        where_clause = " WHERE " + " AND ".join(condicoes)
        sql += where_clause
        sql_count += where_clause

    if ordenar == "score":
        sql += f" ORDER BY {SQL_SCORE} DESC, nota DESC"
    elif followup_filtro == "vencido":
        sql += " ORDER BY proximo_followup ASC"
    else:
        sql += " ORDER BY visto_em DESC, nota DESC"
    sql += " LIMIT ? OFFSET ?"

    with db.session() as conn:
        total_real = conn.execute(sql_count, parametros).fetchone()[0]
        linhas = conn.execute(sql, [*parametros, limit + 1, offset]).fetchall()

    tem_mais = len(linhas) > limit
    return [db.linha_para_dict(linha) for linha in linhas[:limit]], total_real, tem_mais


def listar_nichos() -> list[str]:
    if not db.CAMINHO_BANCO.exists():
        return []
    with db.session() as conn:
        linhas = conn.execute(
            "SELECT DISTINCT nicho FROM leads WHERE nicho IS NOT NULL AND nicho != '' ORDER BY nicho"
        ).fetchall()
    return [linha["nicho"] for linha in linhas]


def obter_por_id(place_id: str) -> dict | None:
    with db.session() as conn:
        linha = conn.execute("SELECT * FROM leads WHERE place_id = ?", (place_id,)).fetchone()
    return dict(linha) if linha else None


def excluir_ignorado(place_id: str) -> tuple[bool, str | None]:
    with db.session() as conn:
        lead = conn.execute("SELECT status FROM leads WHERE place_id = ?", (place_id,)).fetchone()
        if lead is None:
            return False, "not_found"
        if lead["status"] != "ignorado":
            return False, "not_ignored"
        conn.execute("DELETE FROM historico_status WHERE place_id = ?", (place_id,))
        conn.execute("DELETE FROM leads WHERE place_id = ?", (place_id,))
    return True, None


def atualizar_status(place_id: str, novo_status: str) -> bool:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        lead_atual = conn.execute("SELECT status FROM leads WHERE place_id = ?", (place_id,)).fetchone()
        if lead_atual is None:
            return False
        if novo_status in STATUS_QUE_ENCERRAM_FOLLOWUP:
            conn.execute(
                "UPDATE leads SET status = ?, proximo_followup = NULL, atualizado_em = ? WHERE place_id = ?",
                (novo_status, agora, place_id),
            )
        else:
            conn.execute(
                "UPDATE leads SET status = ?, atualizado_em = ? WHERE place_id = ?",
                (novo_status, agora, place_id),
            )
        conn.execute(
            "INSERT INTO historico_status (place_id, status_anterior, status_novo, alterado_em) VALUES (?, ?, ?, ?)",
            (place_id, lead_atual["status"], novo_status, agora),
        )
    return True


def obter_historico(place_id: str) -> list[dict]:
    with db.session() as conn:
        linhas = conn.execute(
            "SELECT status_anterior, status_novo, alterado_em FROM historico_status "
            "WHERE place_id = ? ORDER BY alterado_em DESC",
            (place_id,),
        ).fetchall()
    return [db.linha_para_dict(linha) for linha in linhas]


def ignorar_lead(place_id: str) -> bool:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        cursor = conn.execute(
            "UPDATE leads SET status = 'ignorado', proximo_followup = NULL, atualizado_em = ? WHERE place_id = ?",
            (agora, place_id),
        )
        return cursor.rowcount > 0


def atualizar_observacoes(place_id: str, texto: str) -> bool:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        cursor = conn.execute(
            "UPDATE leads SET observacoes = ?, atualizado_em = ? WHERE place_id = ?",
            (texto, agora, place_id),
        )
        return cursor.rowcount > 0


def atualizar_tags(place_id: str, tags: str) -> bool:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        cursor = conn.execute(
            "UPDATE leads SET tags = ?, atualizado_em = ? WHERE place_id = ?",
            (tags, agora, place_id),
        )
        return cursor.rowcount > 0


def listar_sem_coordenadas() -> list[dict]:
    with db.session() as conn:
        linhas = conn.execute(
            "SELECT place_id, endereco, cidade, estado FROM leads "
            "WHERE lat IS NULL OR lat = 0 OR lng IS NULL OR lng = 0"
        ).fetchall()
    return [db.linha_para_dict(linha) for linha in linhas]


def atualizar_coordenadas(place_id: str, lat: float, lng: float) -> None:
    with db.session() as conn:
        conn.execute("UPDATE leads SET lat = ?, lng = ? WHERE place_id = ?", (lat, lng, place_id))


def obter_fechamento(place_id: str) -> dict | None:
    with db.session() as conn:
        lead = conn.execute(
            "SELECT valor_fechado, data_fechamento, notas_fechamento FROM leads WHERE place_id = ?",
            (place_id,),
        ).fetchone()
        if not lead:
            return None
        linhas = conn.execute(
            "SELECT id, tipo, nome_arquivo, nome_original, criado_em FROM arquivos_lead "
            "WHERE place_id = ? ORDER BY criado_em DESC",
            (place_id,),
        ).fetchall()
    return {
        "lead": dict(lead),
        "arquivos": [dict(l) for l in linhas],
    }


def salvar_fechamento(place_id: str, atualizacoes: dict) -> bool:
    atualizacoes = dict(atualizacoes)
    atualizacoes["atualizado_em"] = datetime.now().isoformat(timespec="seconds")
    set_clause = ", ".join(f"{k} = ?" for k in atualizacoes)
    valores = list(atualizacoes.values()) + [place_id]
    with db.session() as conn:
        rowcount = conn.execute(f"UPDATE leads SET {set_clause} WHERE place_id = ?", valores).rowcount
        return rowcount > 0


def listar_arquivos(place_id: str, tipo: str = "") -> list[dict]:
    with db.session() as conn:
        if tipo:
            linhas = conn.execute(
                "SELECT id, tipo, nome_arquivo, nome_original, criado_em FROM arquivos_lead "
                "WHERE place_id = ? AND tipo = ? ORDER BY criado_em DESC",
                (place_id, tipo),
            ).fetchall()
        else:
            linhas = conn.execute(
                "SELECT id, tipo, nome_arquivo, nome_original, criado_em FROM arquivos_lead "
                "WHERE place_id = ? ORDER BY criado_em DESC",
                (place_id,),
            ).fetchall()
    return [dict(l) for l in linhas]


def registrar_arquivo(place_id: str, tipo: str, nome_arquivo: str, nome_original: str) -> tuple[int, str]:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        cursor = conn.execute(
            "INSERT INTO arquivos_lead (place_id, tipo, nome_arquivo, nome_original, criado_em) VALUES (?, ?, ?, ?, ?)",
            (place_id, tipo, nome_arquivo, nome_original, agora),
        )
        return cursor.lastrowid, agora


def excluir_arquivo(id_arquivo: int) -> str | None:
    with db.session() as conn:
        arquivo = conn.execute(
            "SELECT nome_arquivo FROM arquivos_lead WHERE id = ?",
            (id_arquivo,),
        ).fetchone()
        if not arquivo:
            return None
        nome_arquivo = arquivo["nome_arquivo"]
        conn.execute("DELETE FROM arquivos_lead WHERE id = ?", (id_arquivo,))
    return nome_arquivo
