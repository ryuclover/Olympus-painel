<div align="center">

  <img src="./logo.png" alt="Olympus Painel Logo" width="160" />

  # ⚡ Olympus Painel
  **Plataforma Desktop & Web de Prospecção Geográfica e Gestão Inteligente de Leads B2B**

  <p align="center">
    <a href="#-visão-geral">Visão Geral</a> •
    <a href="#-principais-funcionalidades">Funcionalidades</a> •
    <a href="#-telas-do-sistema">Telas</a> •
    <a href="#-arquitetura--tecnologias">Tecnologias</a> •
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

Combinando uma aplicação desktop de alta performance em **Electron + React** com um backend autônomo em **Python Flask**, o Olympus permite buscar empresas por nicho e raio geográfico (Google Maps / Places), gerenciar o pipeline de vendas em Kanban, agendar reuniões, emitir contratos em PDF e disparar contatos via WhatsApp e Instagram com auxílio de Inteligência Artificial.

---

## ✨ Principais Funcionalidades

- 🗺️ **Prospecção Geográfica Automatizada**: Busca de empresas locais por nicho, cidade e raio em km com extração de contatos, avaliações, telefones e websites.
- 📊 **Dashboard Comercial**: Indicadores em tempo real de taxas de contato, reuniões agendadas, conversões e gráficos de desempenho alimentados por `Recharts`.
- 📋 **Pipeline Visual & Kanban**: Gestão de leads com visualização em lista detalhada, visualização em mapa interativo (`Leaflet`) e quadro Kanban arrastável por estágios (Prospecção, Primeiro Contato, Reunião, Proposta, Fechamento).
- 🤝 **Gerador de Contratos & Documentos**: Wizard completo para criação, customização de cláusulas e exportação instantânea de propostas e contratos profissionais em PDF (`pdfmake`).
- 📅 **Agendador de Reuniões**: Centralização de reuniões comerciais com registro de ata, pauta, links e lembretes de follow-up.
- 💬 **Outreach Multicanal & IA**: Assistente para abordagem de leads com templates dinâmicos, suporte a integração com WhatsApp e Instagram e scripts gerados com IA.
- 🔐 **Painel Administrativo Web Dedicado**: Aplicação web em `olympus-admin` integrada ao **Supabase**, fornecendo controle de acessos, gestão de planos e monitoramento.

---

## 📸 Telas do Sistema

### 📍 Varredura e Busca de Leads por CEP & Localização
> Resolução automática de CEP (ex: `01310-100` -> Bela Vista, São Paulo - SP), busca radial configurável, cálculo de score de conversão e enriquecimento de contatos com badge WhatsApp.

<div align="center">
  <img src="./busca-leads-cep.png" alt="Busca de Leads por CEP no Olympus Painel" width="95%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.3);" />
</div>

<br/>

### 🖥️ Painel Principal de Operações (Desktop)
> Visão centralizada com métricas, funil de prospecção, mapa interativo de clientes e gestão operacional.

<div align="center">
  <img src="./daytona_painel_logado.png" alt="Olympus Painel - Dashboard e Operações" width="95%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.3);" />
</div>

<br/>

### 🛡️ Painel Administrativo Web & Autenticação
> Controle central de usuários, planos e logs com Supabase Auth e interface moderna.

| Dashboard Web Admin | Tela de Autenticação do Painel |
| :---: | :---: |
| <img src="./daytona_admin_dashboard_logado.png" alt="Admin Dashboard" width="480" /> | <img src="./daytona_olympus_login.png" alt="Login Desktop" width="480" /> |

| Acesso Administrativo Web |
| :---: |
| <img src="./daytona_admin_login_tela.png" alt="Login Admin" width="600" /> |

---

## 🏗️ Arquitetura & Tecnologias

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
        AI["Módulo de IA & Mensagens"]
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

### Tecnologias Utilizadas

| Camada | Tecnologias |
| :--- | :--- |
| **Frontend Desktop** | React 19, TypeScript, Vite 8, Tailwind CSS v4, Lucide React, Leaflet, Recharts |
| **Camada Desktop** | Electron 43, Electron Builder, Cross-env, Concurrently |
| **Backend & Automação** | Python, Flask, SQLite, Playwright, Scraper Google Maps |
| **Geração de Docs** | pdfmake para contratos e propostas estruturadas |
| **Painel Web Admin** | React 19, Supabase JS, Bcryptjs, Vite |

---

## 🚀 Instalação e Execução

### Pré-requisitos
- **Node.js** (v20 ou superior)
- **Python** (v3.11 ou v3.14)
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
# Criar e ativar ambiente virtual (opcional mas recomendado)
python -m venv .venv
# No Windows PowerShell:
.venv\Scripts\Activate.ps1

# Instalar dependências do backend
pip install -r backend/requirements.txt
```

### 4. Configurar Variáveis de Ambiente
Copie os exemplos de configuração:
```bash
cp .env.example .env
cp backend/.env.example backend/.env
```
*(Preencha as chaves de API necessárias caso utilize provedores externos de IA ou Google Places).*

### 5. Iniciar em Modo de Desenvolvimento

Para rodar todo o ecossistema (Frontend Web + Backend Python + Electron Desktop) de forma integrada:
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

## 📦 Build e Empacotamento Desktop

Para gerar o instalador executável para Windows (`.exe` com instalador NSIS):

```bash
# Compilar backend e empacotar aplicação desktop completa
npm run build:all
```
O executável final estará disponível no diretório `release/`.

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
