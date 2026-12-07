"""Registro centralizado dos blueprints da API REST."""

from . import (
    agente,
    busca,
    config,
    contratos,
    dashboard,
    disparo_whatsapp,
    leads,
    templates,
    whatsapp_bot,
)


def register_blueprints(app):
    """Registra todos os blueprints ativos na instância Flask."""
    for modulo in (
        busca,
        config,
        leads,
        dashboard,
        templates,
        contratos,
        disparo_whatsapp,
        agente,
        whatsapp_bot,
    ):
        app.register_blueprint(modulo.bp)
