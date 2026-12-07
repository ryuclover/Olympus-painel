"""Utilitários de verificação de site, score básico e persistência de leads no SQLite."""

import logging
import sqlite3
import ssl
import urllib.request
from typing import Optional

logger = logging.getLogger(__name__)

_CONSTRUTORES = [
    "wix.com",
    "weebly.com",
    "squarespace.com",
    "godaddy.com",
    "jimdo.com",
    "webnode.com",
    "canva.site",
    "sites.google.com",
]


def verificar_site(url: Optional[str]) -> str:
    """Verifica a disponibilidade e qualidade HTTPS/construtor do site do lead."""
    if not url:
        return "sem_site"
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    for construtor in _CONSTRUTORES:
        if construtor in url:
            return "construtor"

    def _tentar(url_alvo: str, method: str = "HEAD") -> int:
        try:
            ctx = ssl.create_default_context()
            req = urllib.request.Request(
                url_alvo, headers={"User-Agent": "Mozilla/5.0"}, method=method
            )
            with urllib.request.urlopen(req, timeout=6, context=ctx) as resp:
                return resp.status
        except ssl.SSLError:
            return -2
        except Exception:
            return -1

    status = _tentar(url, "HEAD")
    if status == 405:
        status = _tentar(url, "GET")

    if status == -2:
        return "sem_https"

    if status < 0:
        url_http = url.replace("https://", "http://")
        status_http = _tentar(url_http, "HEAD")
        if status_http == 405:
            status_http = _tentar(url_http, "GET")
        if 0 < status_http < 400:
            return "sem_https"
        return "fora_do_ar"

    return "ok" if status < 400 else "fora_do_ar"


def calcular_score_basico(avaliacao: float, total_avaliacoes: int, site_status: str) -> int:
    """Calcula score 0-100 baseado em nota, volume de avaliações e status do site."""
    nota = min(avaliacao / 5.0, 1.0) * 40
    volume = min(total_avaliacoes / 200.0, 1.0) * 20
    site_bonus = {
        "sem_site": 40,
        "fora_do_ar": 35,
        "sem_https": 25,
        "construtor": 20,
        "ok": 0,
    }.get(site_status, 0)
    return int(nota + volume + site_bonus)


def salvar_leads(conn: sqlite3.Connection, leads: list[dict]) -> tuple[int, int]:
    """Insere ou atualiza leads no SQLite, retornando (salvos, novos)."""
    if not leads:
        return 0, 0

    place_ids = [lead["place_id"] for lead in leads if lead.get("place_id")]
    existentes = set()
    if place_ids:
        placeholders = ",".join("?" * len(place_ids))
        linhas = conn.execute(
            f"SELECT place_id FROM leads WHERE place_id IN ({placeholders})", place_ids
        ).fetchall()
        existentes = {r[0] for r in linhas}

    salvos = 0
    num_novos = 0

    for lead in leads:
        try:
            lead.setdefault("foto_url", None)
            lead.setdefault("tipo_telefone", "nenhum")
            lead.setdefault("tem_whatsapp", 0)
            lead.setdefault("whatsapp_link", None)
            lead.setdefault("url_maps", None)
            lead.setdefault("observacoes", "")
            lead.setdefault("observacao", "")

            if lead.get("place_id") not in existentes:
                num_novos += 1

            conn.execute(
                """
                INSERT INTO leads (
                    place_id, nome, categoria, avaliacao, total_avaliacoes,
                    telefone, endereco, cidade, estado, site, site_status,
                    lat, lng, score, status, foto_url, tipo_telefone, tem_whatsapp,
                    whatsapp_link, url_maps, observacoes, observacao, atualizado_em
                ) VALUES (
                    :place_id, :nome, :categoria, :avaliacao, :total_avaliacoes,
                    :telefone, :endereco, :cidade, :estado, :site, :site_status,
                    :lat, :lng, :score, 'novo', :foto_url, :tipo_telefone, :tem_whatsapp,
                    :whatsapp_link, :url_maps, :observacoes, :observacao, datetime('now')
                )
                ON CONFLICT(place_id) DO UPDATE SET
                    lat = COALESCE(excluded.lat, leads.lat),
                    lng = COALESCE(excluded.lng, leads.lng),
                    foto_url = COALESCE(excluded.foto_url, leads.foto_url),
                    tipo_telefone = COALESCE(excluded.tipo_telefone, leads.tipo_telefone),
                    tem_whatsapp = COALESCE(excluded.tem_whatsapp, leads.tem_whatsapp),
                    whatsapp_link = COALESCE(excluded.whatsapp_link, leads.whatsapp_link),
                    url_maps = COALESCE(excluded.url_maps, leads.url_maps),
                    telefone = COALESCE(excluded.telefone, leads.telefone),
                    observacoes = CASE WHEN leads.observacoes IS NULL OR leads.observacoes = '' THEN excluded.observacoes ELSE leads.observacoes END,
                    observacao = CASE WHEN leads.observacao IS NULL OR leads.observacao = '' THEN excluded.observacao ELSE leads.observacao END,
                    atualizado_em = datetime('now')
                """,
                lead,
            )
            salvos += 1
        except Exception as e:
            logger.warning("Erro ao salvar lead %s: %s", lead.get("nome"), e)
    conn.commit()
    return salvos, num_novos
