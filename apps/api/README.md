# Olympus-Painel — Backend (`apps/api`)

API REST em Flask + Waitress servida por padrão em `http://localhost:9001`.

## Como rodar

```powershell
cd apps/api
python -m pip install -r requirements.txt
python app.py
```

## Arquitetura em camadas

```text
apps/api/
├── app.py                        # Entrypoint fino (instancia create_app)
├── pyproject.toml                # Configuração de pytest e ruff
├── build_backend.spec            # Spec PyInstaller para gerar backend.exe
├── requirements.txt              # Dependências Python
├── src/olympus_api/
│   ├── config.py                 # Settings carregadas via ambiente
│   ├── factory.py                # Application Factory (create_app)
│   ├── core/                     # db.session(), paths, constants, log_store, phone
│   ├── repositories/             # Acesso SQLite isolado por domínio
│   ├── routes/                   # Blueprints HTTP finos
│   ├── services/                 # Busca Maps, IA, Hunter, Reuniões e WhatsApp Bot
│   └── scraper_google_maps/      # Scraper concorrente em Playwright
└── tests/                        # Suíte isolada com SQLite efêmero (tmp_path) e mocks
```

## Testes

```powershell
cd apps/api
python -m pytest tests -v
```
