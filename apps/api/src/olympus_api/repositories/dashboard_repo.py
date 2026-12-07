"""Repositório SQL para métricas do dashboard."""

from olympus_api.core import db


def obter_metricas() -> dict:
    with db.session() as conn:
        total_leads = conn.execute("SELECT COUNT(*) as c FROM leads").fetchone()["c"]
        funil_query = conn.execute("SELECT status, COUNT(*) as c FROM leads GROUP BY status").fetchall()
        funil = {f["status"]: f["c"] for f in funil_query}

        categorias_query = conn.execute(
            """
            SELECT
                categoria,
                COUNT(*) as total,
                SUM(CASE WHEN status != 'novo' THEN 1 ELSE 0 END) as contatados,
                SUM(CASE WHEN status = 'fechado' THEN 1 ELSE 0 END) as fechados
            FROM leads
            WHERE categoria IS NOT NULL AND categoria != ''
            GROUP BY categoria
            ORDER BY total DESC
            LIMIT 10
            """
        ).fetchall()

        nichos = [
            {
                "categoria": c["categoria"],
                "total": c["total"],
                "contatados": c["contatados"] or 0,
                "fechados": c["fechados"] or 0,
            }
            for c in categorias_query
        ]

        score_novo = conn.execute("SELECT AVG(score) as s FROM leads WHERE status = 'novo'").fetchone()["s"] or 0
        score_contatado = conn.execute("SELECT AVG(score) as s FROM leads WHERE status != 'novo'").fetchone()["s"] or 0

    return {
        "total_leads": total_leads,
        "funil": funil,
        "nichos": nichos,
        "score_medio_novo": round(score_novo, 1),
        "score_medio_contatado": round(score_contatado, 1),
    }
