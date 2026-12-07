"""Repositório SQL para templates de mensagem WhatsApp."""

from datetime import datetime

from olympus_api.core import db


def listar() -> list[dict]:
    with db.session() as conn:
        linhas = conn.execute("SELECT * FROM mensagens_template ORDER BY criado_em DESC").fetchall()
        return [db.linha_para_dict(linha) for linha in linhas]


def criar(titulo: str, mensagem: str) -> int:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        cur = conn.execute(
            "INSERT INTO mensagens_template (titulo, mensagem, is_padrao, criado_em, atualizado_em) VALUES (?, ?, 0, ?, ?)",
            (titulo, mensagem, agora, agora),
        )
        return cur.lastrowid


def atualizar(template_id: int, titulo: str, mensagem: str) -> None:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        conn.execute(
            "UPDATE mensagens_template SET titulo = ?, mensagem = ?, atualizado_em = ? WHERE id = ?",
            (titulo, mensagem, agora, template_id),
        )


def excluir(template_id: int) -> None:
    with db.session() as conn:
        conn.execute("DELETE FROM mensagens_template WHERE id = ?", (template_id,))


def definir_padrao(template_id: int) -> None:
    agora = datetime.now().isoformat(timespec="seconds")
    with db.session() as conn:
        conn.execute("UPDATE mensagens_template SET is_padrao = 0, atualizado_em = ?", (agora,))
        conn.execute(
            "UPDATE mensagens_template SET is_padrao = 1, atualizado_em = ? WHERE id = ?",
            (agora, template_id),
        )
