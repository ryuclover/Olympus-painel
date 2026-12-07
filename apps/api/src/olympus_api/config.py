"""Configurações centralizadas da aplicação carregadas via variáveis de ambiente."""

import os
from dataclasses import dataclass, field
from pathlib import Path

API_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = API_DIR.parent.parent


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_origins(raw: str | None) -> list[str]:
    if not raw:
        return ["http://localhost:9000", "http://127.0.0.1:9000", "null"]
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    port: int = field(default_factory=lambda: int(os.environ.get("PORT", 9001)))
    debug: bool = field(default_factory=lambda: _parse_bool(os.environ.get("OLYMPUS_DEBUG"), False))
    log_level: str = field(default_factory=lambda: os.environ.get("OLYMPUS_LOG_LEVEL", "INFO").upper())
    cors_origins: list[str] = field(
        default_factory=lambda: _parse_origins(os.environ.get("OLYMPUS_CORS_ORIGINS"))
    )
    db_path: Path | None = field(
        default_factory=lambda: Path(p) if (p := os.environ.get("OLYMPUS_DB_PATH")) else None
    )
    frontend_dist: Path = field(default_factory=lambda: REPO_ROOT / "apps" / "desktop" / "dist")
    admin_dist: Path = field(default_factory=lambda: REPO_ROOT / "apps" / "admin" / "dist")
