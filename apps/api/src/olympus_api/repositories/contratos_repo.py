"""Repositório SQL para contratos."""

import json
from datetime import datetime

from olympus_api.core import db


def listar() -> list[dict]:
    with db.session() as conn:
        cursor = conn.execute(
            "SELECT id, cliente_nome, projeto_nome, valor_total, status, criado_em, atualizado_em "
            "FROM contratos ORDER BY criado_em DESC"
        )
        return [db.linha_para_dict(linha) for linha in cursor.fetchall()]


def buscar_por_id(contrato_id: int) -> dict | None:
    with db.session() as conn:
        linha = conn.execute("SELECT * FROM contratos WHERE id = ?", (contrato_id,)).fetchone()
        if not linha:
            return None
        contrato = db.linha_para_dict(linha)
    if contrato.get("dados_json"):
        try:
            contrato["dados"] = json.loads(contrato["dados_json"])
        except Exception:
            contrato["dados"] = {}
    else:
        contrato["dados"] = {}
    return contrato


def criar(cliente_nome: str, projeto_nome: str, valor_total: float, status: str, dados: dict) -> int:
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dados_json = json.dumps(dados)
    with db.session() as conn:
        cursor = conn.execute(
            """
            INSERT INTO contratos (cliente_nome, projeto_nome, valor_total, status, dados_json, criado_em, atualizado_em)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (cliente_nome, projeto_nome, valor_total, status, dados_json, agora, agora),
        )
        return cursor.lastrowid


def atualizar(contrato_id: int, cliente_nome: str, projeto_nome: str, valor_total: float, status: str, dados: dict) -> None:
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dados_json = json.dumps(dados)
    with db.session() as conn:
        conn.execute(
            """
            UPDATE contratos
            SET cliente_nome = ?, projeto_nome = ?, valor_total = ?, status = ?, dados_json = ?, atualizado_em = ?
            WHERE id = ?
            """,
            (cliente_nome, projeto_nome, valor_total, status, dados_json, agora, contrato_id),
        )


def excluir(contrato_id: int) -> None:
    with db.session() as conn:
        conn.execute("DELETE FROM contratos WHERE id = ?", (contrato_id,))
