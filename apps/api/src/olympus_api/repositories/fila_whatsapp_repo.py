"""Repositório SQL para fila de disparo WhatsApp."""

from olympus_api.core import db


def listar_fila() -> tuple[list[dict], dict]:
    with db.session() as conn:
        linhas = conn.execute(
            """
            SELECT f.*, l.categoria, l.cidade, l.site, l.score
            FROM fila_whatsapp f
            LEFT JOIN leads l ON f.lead_id = l.place_id
            ORDER BY
                CASE f.status
                    WHEN 'processando' THEN 1
                    WHEN 'pendente' THEN 2
                    WHEN 'falha' THEN 3
                    ELSE 4
                END,
                f.agendado_para ASC, f.id ASC
            """
        ).fetchall()

        totais = conn.execute(
            """
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN status = 'pendente' THEN 1 ELSE 0 END) as pendentes,
                SUM(CASE WHEN status = 'enviado' THEN 1 ELSE 0 END) as enviados,
                SUM(CASE WHEN status = 'falha' THEN 1 ELSE 0 END) as falhas
            FROM fila_whatsapp
            """
        ).fetchone()

    itens = [db.linha_para_dict(linha) for linha in linhas]
    stats = {
        "total": totais["total"] or 0,
        "pendentes": totais["pendentes"] or 0,
        "enviados": totais["enviados"] or 0,
        "falhas": totais["falhas"] or 0,
    }
    return itens, stats


def inserir_lote(itens: list[tuple[str, str, str, str, str]]) -> int:
    with db.session() as conn:
        for item in itens:
            conn.execute(
                """
                INSERT INTO fila_whatsapp (
                    lead_id, nome, telefone, mensagem, status, agendado_para, criado_em, atualizado_em
                ) VALUES (?, ?, ?, ?, 'pendente', ?, datetime('now'), datetime('now'))
                """,
                item,
            )
    return len(itens)


def limpar(apenas_concluidos: bool = False) -> None:
    with db.session() as conn:
        if apenas_concluidos:
            conn.execute("DELETE FROM fila_whatsapp WHERE status IN ('enviado', 'cancelado', 'falha')")
        else:
            conn.execute("DELETE FROM fila_whatsapp")


def contar_pendentes() -> int:
    with db.session() as conn:
        linha = conn.execute("SELECT COUNT(*) as total FROM fila_whatsapp WHERE status = 'pendente'").fetchone()
    return linha["total"] if linha else 0


def cancelar_pendentes() -> int:
    with db.session() as conn:
        cur = conn.execute(
            "UPDATE fila_whatsapp SET status = 'cancelado', atualizado_em = datetime('now') WHERE status = 'pendente'"
        )
        return cur.rowcount


def atualizar_status(item_id: int, novo_status: str, erro: str | None = None) -> None:
    with db.session() as conn:
        if novo_status == "enviado":
            conn.execute(
                """
                UPDATE fila_whatsapp
                SET status = 'enviado', enviado_em = datetime('now'), atualizado_em = datetime('now')
                WHERE id = ?
                """,
                (item_id,),
            )
            item = conn.execute("SELECT lead_id FROM fila_whatsapp WHERE id = ?", (item_id,)).fetchone()
            if item and item["lead_id"]:
                conn.execute(
                    "UPDATE leads SET status = 'contatado', atualizado_em = datetime('now') WHERE place_id = ?",
                    (item["lead_id"],),
                )
        else:
            conn.execute(
                """
                UPDATE fila_whatsapp
                SET status = ?, erro = ?, atualizado_em = datetime('now')
                WHERE id = ?
                """,
                (novo_status, erro, item_id),
            )
