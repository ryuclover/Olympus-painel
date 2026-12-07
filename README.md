<div align="center">

  <img src="./docs/assets/logo.png" alt="Olympus Painel Logo" width="150" />

  # ⚡ Olympus Painel
  **Plataforma Desktop & Web de Prospecção Geográfica, CRM e Agente IA Comercial B2B**

  <p align="center">
    <a href="#-visão-geral">Visão Geral</a> •
    <a href="#-principais-funcionalidades">Funcionalidades</a> •
    <a href="#-arquitetura--estrutura-do-monorepo">Arquitetura</a> •
    <a href="#-instalação-e-execução">Instalação</a> •
    <a href="#-telas-do-sistema">Telas</a>
  </p>

  <p align="center">
    <img src="https://github.com/ryuclover/Olympus-painel/actions/workflows/ci.yml/badge.svg" alt="CI" />
    <img src="https://img.shields.io/badge/Electron-43.4-47848F?style=for-the-badge&logo=electron&logoColor=white" alt="Electron" />
    <img src="https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React 19" />
    <img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" />
    <img src="https://img.shields.io/badge/Python_Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
    <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
    <img src="https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase" />
  </p>

</div>

---

## 📌 Visão Geral

O **Olympus Painel** é uma plataforma modular para equipes comerciais, agências e consultorias escalarem a prospecção B2B local e conduzirem negociações ponta a ponta.

O projeto é estruturado como um **monorepo simétrico (`apps/`)** combinando:
- **`apps/desktop`**: Aplicação desktop (`Electron` + `React 19` + `TypeScript`) organizada em **Feature-Sliced Design**.
- **`apps/api`**: API REST em `Python Flask` com arquitetura em camadas (**Factory → Routes → Services → Repositories → SQLite**).
- **`apps/admin`**: Painel administrativo web dedicado integrado ao **Supabase**.

> Consulte o documento completo de decisões técnicas e diagramas em **[docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md)**.

---

## ✨ Principais Funcionalidades

- 🗺️ **Prospecção Geográfica Automatizada**: Busca de empresas por nicho, CEP/cidade e raio em km via scraper concorrente em Playwright ou Google Places API.
- 🤖 **Agente IA (SDR) & AI Web Hunter**: Atendimento comercial via WhatsApp Web (Playwright), guia de vendas configurável e busca inteligente com fallback multi-provedor (`Gemini`, `Groq`, `NVIDIA`).
- 📊 **Dashboard & Pipeline CRM**: Indicadores em tempo real do funil, visualização em lista, mapa interativo (`Leaflet`) e quadro Kanban arrastável.
- 🤝 **Gerador de Contratos em PDF**: Wizard completo de criação, edição e exportação de propostas e contratos (`pdfmake`).
- 📅 **Agendador de Reuniões**: Gestão de reuniões comerciais com sincronização automática de status no CRM.
- 💬 **Fila WhatsApp Anti-Ban**: Templates dinâmicos com Spintax e intervalos aleatórios ([Guia Anti-Ban](./docs/GUIA_WHATSAPP_ANTI_BAN.md)).
- 🔐 **Painel Administrativo Web (`apps/admin`)**: Gestão de contas, planos e licenças com Supabase.

---

## 🏗️ Arquitetura & Estrutura do Monorepo

```text
Olympus-painel/
├── .github/workflows/ci.yml     # Pipeline CI (pytest, oxlint, tsc, vite build)
├── apps/
│   ├── api/                     # Backend Python em camadas (src/olympus_api/)
│   │   ├── app.py               # Entrypoint fino (create_app)
│   │   ├── pyproject.toml       # Config pytest & ruff
│   │   ├── src/olympus_api/     # config, factory, core, repositories, services, routes
│   │   └── tests/               # Suíte isolada com SQLite efêmero e mocks HTTP
│   ├── desktop/                 # App Electron + React Feature-Sliced
│   │   ├── electron/            # main.cjs, preload.cjs, splash.html
│   │   └── src/                 # app/, shared/ (httpClient), features/*
│   └── admin/                   # Painel Web Admin (React + Supabase)
├── docs/                        # ARCHITECTURE.md, guias, assets e screenshots
├── infra/docker/                # Dockerfile multi-stage, docker-compose e Cloud Build
├── scripts/                     # Automação de build desktop, deploy GCP e ícone
├── LICENSE                      # Licença MIT
└── package.json                 # Orquestrador npm workspaces
```

---

## 🚀 Instalação e Execução

### Pré-requisitos
- **Node.js** 20+
- **Python** 3.11+
- **Git**

### 1. Instalar dependências do Monorepo e API
```powershell
git clone https://github.com/ryuclover/Olympus-painel.git
cd Olympus-painel

# Instala workspaces (apps/desktop e apps/admin) e ferramentas da raiz
npm install

# Ambiente Python
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r apps/api/requirements.txt
```

### 2. Variáveis de Ambiente
```powershell
cp .env.example .env
cp apps/api/.env.example apps/api/.env
```

### 3. Executar em Desenvolvimento
```powershell
# Frontend + API Python + Electron integrados
npm run dev:full
```

Ou separadamente:
```powershell
npm run dev          # Desktop web em http://localhost:9000
npm run dev:api      # API Flask em http://localhost:9001
npm run dev:admin    # Admin web
npm run dev:electron # Janela Electron
```

### 4. Qualidade, Testes e Builds
```powershell
npm run test:api     # Suíte pytest isolada (21 testes)
npm run lint         # Oxlint em todo o workspace JS/TS
npm run build        # Typecheck + Vite build (apps/desktop)
npm run build:admin  # Typecheck + Vite build (apps/admin)
.\scripts\build.ps1  # Empacota backend.exe + instalador Windows (.exe)
```

---

## 📸 Telas do Sistema

### 📍 Varredura e Busca de Leads por CEP & Localização
<div align="center">
  <img src="./docs/screenshots/busca-leads-cep.png" alt="Busca de Leads por CEP no Olympus Painel" width="95%" />
</div>

### 🖥️ Painel Principal de Operações
<div align="center">
  <img src="./docs/screenshots/painel-dashboard.png" alt="Olympus Painel - Dashboard e Operações" width="95%" />
</div>

### 🛡️ Painel Administrativo Web & Autenticação
| Dashboard Web Admin | Tela de Autenticação do Painel |
| :---: | :---: |
| <img src="./docs/screenshots/admin-dashboard.png" alt="Admin Dashboard" width="480" /> | <img src="./docs/screenshots/login-desktop.png" alt="Login Desktop" width="480" /> |

| Acesso Administrativo Web |
| :---: |
| <img src="./docs/screenshots/admin-login.png" alt="Login Admin" width="600" /> |

---

## 📄 Licença

Distribuído sob a licença **MIT**. Veja [LICENSE](./LICENSE) para mais detalhes.

## 👨‍💻 Autor

Desenvolvido por **[Gabriel (ryuclover)](https://github.com/ryuclover)**.  
Confira mais projetos em **[Guia dos meus projetos](https://github.com/ryuclover/Guia-dos-meus-projetos)**.
