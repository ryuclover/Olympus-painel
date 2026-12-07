# Olympus-Painel — Backend

API REST em Flask + Waitress servida por padrão em `http://localhost:9001`.

## Como rodar

```powershell
cd backend
python -m pip install -r requirements.txt
python app.py
```

## Estrutura de pastas

```text
backend/
├── app.py                   # Entrypoint Flask + Waitress + static serving
├── build_backend.spec       # Spec PyInstaller para gerar backend.exe
├── requirements.txt         # Dependências Python
├── core/                    # Banco SQLite, constantes, caminhos, logs e telefone
├── routes/                  # Blueprints REST (/api/buscar, /api/leads, /api/agente, etc.)
├── services/                # Busca Maps, IA, AI Web Hunter, reuniões e WhatsApp Bot
├── scraper_google_maps/     # Scraper concorrente em Playwright
└── tests/                   # Suíte de testes automatizados
```

## Principais grupos de rotas

- `/api/buscar*`, `/api/logs`, `/api/info` — Busca de leads e diagnóstico do sistema
- `/api/leads*`, `/api/nichos` — CRM de leads, geocodificação, fechamento e arquivos
- `/api/dashboard/metrics` — Indicadores do funil e nichos
- `/api/agente/*`, `/api/reunioes*`, `/api/ia-hunter/*` — Agente IA, reuniões e AI Web Hunter
- `/api/whatsapp/*` — WhatsApp Bot Playwright e fila de disparo anti-ban
- `/api/contratos*`, `/api/templates*`, `/api/configuracoes*` — Contratos, templates e chaves de IA
