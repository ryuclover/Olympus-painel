<div align="center">

  <img src="./docs/assets/logo.png" alt="Olympus Painel Logo" width="160" />

  # ⚡ Olympus Painel
  **Plataforma Desktop & Web de Prospecção Geográfica e Gestão Inteligente de Leads B2B**

  <p align="center">
    <a href="#-visão-geral">Visão Geral</a> •
    <a href="#-principais-funcionalidades">Funcionalidades</a> •
    <a href="#-telas-do-sistema">Telas</a> •
    <a href="#-arquitetura--estrutura-de-pastas">Arquitetura</a> •
    <a href="#-instalação-e-execução">Instalação</a> •
    <a href="#-painel-administrativo">Admin Web</a>
  </p>

  <p align="center">
    <img src="https://img.shields.io/badge/Electron-43.4-47848F?style=for-the-badge&logo=electron&logoColor=white" alt="Electron" />
    <img src="https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React 19" />
    <img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" />
    <img src="https://img.shields.io/badge/Tailwind_CSS_v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
    <img src="https://img.shields.io/badge/Python_Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
    <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
    <img src="https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase" />
  </p>

</div>

---

## 📌 Visão Geral

O **Olympus Painel** é uma solução completa para equipes comerciais, agências e consultorias que precisam escalar a prospecção de clientes e gerenciar relacionamentos de forma centralizada.

Combinando uma aplicação desktop em **Electron + React** com um backend autônomo em **Python Flask**, o Olympus permite buscar empresas por nicho e raio geográfico (Google Maps / Places + AI Web Hunter), gerenciar o pipeline de vendas em Kanban, agendar reuniões, emitir contratos em PDF e automatizar abordagens via WhatsApp com auxílio de Inteligência Artificial.

---

## ✨ Principais Funcionalidades

- 🗺️ **Prospecção Geográfica Automatizada**: Busca de empresas locais por nicho, CEP/cidade e raio em km com extração de contatos, avaliações, telefones e websites.
- 🤖 **Agente IA (SDR) & AI Web Hunter**: Atendimento comercial autônomo via WhatsApp Web (Playwright), guia de vendas configurável e busca inteligente de leads na web com fallback multi-provedor (Gemini, Groq, NVIDIA).
- 📊 **Dashboard Comercial**: Indicadores em tempo real do funil, desempenho por nicho e acompanhamento de leads fechados/ignorados.
- 📋 **Pipeline Visual & Kanban**: Gestão de leads com lista detalhada, mapa interativo (`Leaflet`) e quadro Kanban por estágios.
- 🤝 **Gerador de Contratos & Documentos**: Wizard completo para criação, customização de cláusulas e exportação de propostas e contratos em PDF (`pdfmake`).
- 📅 **Agendador de Reuniões**: Centralização de reuniões comerciais com registro de pauta, links e atualização automática de status no CRM.
- 💬 **Fila WhatsApp Anti-Ban**: Templates dinâmicos com Spintax e fila controlada para abordagem segura. Veja [Guia WhatsApp Anti-Ban](./docs/GUIA_WHATSAPP_ANTI_BAN.md).
- 🔐 **Painel Administrativo Web Dedicado**: Aplicação web em `olympus-admin` integrada ao **Supabase**, fornecendo controle de acessos e licenças.

---

## 📸 Telas do Sistema

### 📍 Varredura e Busca de Leads por CEP & Localização
> Resolução automática de CEP (ex: `01310-100` -> Bela Vista, São Paulo - SP), busca radial configurável, cálculo de score de conversão e enriquecimento de contatos com badge WhatsApp.

<div align="center">
  <img src="./docs/screenshots/busca-leads-cep.png" alt="Busca de Leads por CEP no Olympus Painel" width="95%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.3);" />
</div>

<br/>

### 🖥️ Painel Principal de Operações (Desktop)
> Visão centralizada com métricas, funil de prospecção, mapa interativo de clientes e gestão operacional.

<div align="center">
  <img src="./docs/screenshots/painel-dashboard.png" alt="Olympus Painel - Dashboard e Operações" width="95%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.3);" />
</div>

<br/>

### 🛡️ Painel Administrativo Web & Autenticação
> Controle central de usuários, planos e licenças com Supabase Auth.

| Dashboard Web Admin | Tela de Autenticação do Painel |
| :---: | :---: |
| <img src="./docs/screenshots/admin-dashboard.png" alt="Admin Dashboard" width="480" /> | <img src="./docs/screenshots/login-desktop.png" alt="Login Desktop" width="480" /> |

| Acesso Administrativo Web |
| :---: |
| <img src="./docs/screenshots/admin-login.png" alt="Login Admin" width="600" /> |

---

## 🏗️ Arquitetura & Estrutura de Pastas

```mermaid
flowchart LR
    subgraph DesktopApp["🖥️ Aplicação Desktop (Electron)"]
        UI["React 19 + TypeScript\nTailwind CSS v4 + Vite"]
        IPC["Electron Main / Preload\nProcess Bridge"]
    end

    subgraph LocalBackend["⚙️ Backend Local (Python)"]
        Flask["API Flask :9001"]
        DB[(SQLite Local)]
        Scraper["Google Maps Scraper\n/ Places API"]
        AI["Agente IA, Hunter\n& WhatsApp Bot"]
    end

    subgraph CloudAdmin["☁️ Admin Web (olympus-admin)"]
        AdminReact["React + Vite\nPainel Administrativo"]
        Supa[(Supabase Auth & Database)]
    end

    UI --> IPC
    IPC --> Flask
    Flask --> DB
    Flask --> Scraper
    Flask --> AI
    AdminReact --> Supa
```

```text
Olympus-painel/
├── backend/                     # API REST Flask + Waitress (:9001)
│   ├── app.py                   # Entrypoint do servidor e servir estáticos
│   ├── build_backend.spec       # Spec PyInstaller para executável standalone
│   ├── core/                    # Banco SQLite, constantes, paths, logs e telefone
│   ├── routes/                  # Blueprints REST (/api/leads, /api/buscar, /api/agente...)
│   ├── services/                # Regras de negócio (Maps, IA, Hunter, Reuniões, WhatsApp)
│   ├── scraper_google_maps/     # Motor concorrente de scraping em Playwright
│   └── tests/                   # Suíte de testes automatizados
├── src/                         # Frontend Desktop & Web (React 19 + TypeScript)
│   ├── components/              # Componentes de layout, leads e agente IA
│   ├── contexts/                # AuthContext (Supabase + sessão local)
│   ├── lib/                     # Helpers HTTP (api.ts) e mapeadores (leadMapper.ts)
│   ├── pages/                   # Páginas principais e wizard de contratos
│   └── types/                   # Tipagens TypeScript compartilhadas
├── electron/                    # Camada Desktop Electron (main.cjs, preload.cjs, splash.html)
├── olympus-admin/               # Painel web administrativo (React + Supabase)
├── scripts/                     # Scripts de build, deploy GCP, ícone e limpeza dev
├── docs/                        # Guias de build, deploy cloud, anti-ban e screenshots
├── Dockerfile                   # Imagem multi-stage (Painel + Admin + Backend)
└── docker-compose.yml           # Orquestração local em container
```

### Tecnologias Utilizadas

| Camada | Tecnologias |
| :--- | :--- |
| **Frontend Desktop** | React 19, TypeScript, Vite 8, Tailwind CSS v4, Lucide React, Leaflet |
| **Camada Desktop** | Electron 43, Electron Builder, Cross-env, Concurrently |
| **Backend & Automação** | Python, Flask, Waitress, SQLite, Playwright, Scraper Google Maps |
| **Geração de Docs** | pdfmake para contratos e propostas estruturadas |
| **Painel Web Admin** | React 19, Supabase JS, Vite |

---

## 🚀 Instalação e Execução

### Pré-requisitos
- **Node.js** (v20 ou superior)
- **Python** (v3.11 ou superior)
- **Git**

### 1. Clonar o repositório
```bash
git clone https://github.com/ryuclover/Olympus-painel.git
cd Olympus-painel
```

### 2. Configurar o Frontend e Dependências
```bash
npm install
```

### 3. Configurar o Backend Python
```bash
python -m venv .venv
# No Windows PowerShell:
.venv\Scripts\Activate.ps1

pip install -r backend/requirements.txt
```

### 4. Configurar Variáveis de Ambiente
```bash
cp .env.example .env
cp backend/.env.example backend/.env
```
*(Preencha as chaves de API necessárias caso utilize provedores externos de IA, Supabase ou Google Places).*

### 5. Iniciar em Modo de Desenvolvimento
```bash
npm run dev:full
```

Ou execute separadamente:
```bash
# Terminal 1 - Frontend (Vite na porta 9000)
npm run dev

# Terminal 2 - Backend Python (Flask na porta 9001)
cd backend
python app.py

# Terminal 3 - Electron Desktop
npm run dev:electron
```

---

## 📦 Build, Empacotamento e Deploy

- **Instalador Windows (`.exe`)**: execute `.\scripts\build.ps1` (detalhes em [docs/BUILD_DESKTOP.md](./docs/BUILD_DESKTOP.md)).
- **Deploy Cloud Run / Docker**: consulte [docs/DEPLOY_GOOGLE_CLOUD.md](./docs/DEPLOY_GOOGLE_CLOUD.md) ou execute `.\scripts\deploy_gcp.ps1`.

---

## 🌐 Painel Administrativo (`olympus-admin`)

Para executar o painel web de controle de usuários e planos:
```bash
cd olympus-admin
npm install
npm run dev
```

---

## 👨‍💻 Autor

Desenvolvido por **[Gabriel (ryuclover)](https://github.com/ryuclover)**.  
Acesse o **[Guia dos meus projetos](https://github.com/ryuclover/Guia-dos-meus-projetos)** para conferir outros projetos e ferramentas!
