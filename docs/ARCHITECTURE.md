# Arquitetura do Olympus Painel

Este documento descreve a organização do monorepo, as fronteiras entre camadas, o fluxo de dados ponta a ponta e as principais decisões arquiteturais (ADRs).

---

## 1. Visão Geral do Monorepo

O repositório segue um layout simétrico baseado em `apps/` e `infra/`, mantendo a raiz enxuta:

- **`apps/desktop`**: Aplicação Desktop & Web (`Electron 43` + `React 19` + `TypeScript` + `Vite 8` + `Tailwind CSS v4`).
- **`apps/api`**: API REST local/cloud (`Python` + `Flask` + `Waitress` + `SQLite` + `Playwright`).
- **`apps/admin`**: Painel administrativo web (`React 19` + `Supabase`).
- **`infra/docker`**: Contêiner multi-stage e Cloud Build para publicação em nuvem.
- **`scripts`**: Automação de build Windows (`.exe`), deploy GCP e geração de ícone.

---

## 2. Diagrama de Camadas & Fluxo de Dados

```mermaid
flowchart LR
    subgraph Desktop["apps/desktop (Feature-Sliced)"]
        UI["features/* (Pages & Components)"]
        HTTP["shared/api/httpClient.ts"]
        IPC["electron/main.cjs"]
    end

    subgraph API["apps/api (Layered Architecture)"]
        Factory["factory.py / create_app()"]
        Routes["routes/ (Blueprints REST)"]
        Services["services/ (Maps, IA, Hunter, WhatsApp)"]
        Repos["repositories/ (SQL Isolado)"]
        SQLite[(SQLite WAL)]
    end

    subgraph Admin["apps/admin"]
        AdminUI["DashboardAdmin / Login"]
        Supa[(Supabase Auth & DB)]
    end

    UI --> HTTP
    HTTP --> Routes
    IPC -->|Spawn & Healthcheck| Factory
    Factory --> Routes
    Routes --> Services
    Routes --> Repos
    Services --> Repos
    Repos --> SQLite
    AdminUI --> Supa
```

---

## 3. Camadas Internas

### Backend (`apps/api/src/olympus_api/`)
1. **`config.py` e `factory.py`**: `Settings` centraliza variáveis de ambiente (`PORT`, `OLYMPUS_DEBUG`, `OLYMPUS_CORS_ORIGINS`, `OLYMPUS_DB_PATH`). `create_app()` inicializa o Flask sem *side-effects* globais no import e suprime stacktraces em produção (`debug=False`).
2. **`core/`**: Utilitários transversais (`db.session()` transacional, `paths.py`, `constants.py`, `log_store.py`, `phone.py`).
3. **`repositories/`**: Isola queries SQL por agregado (`leads_repo`, `dashboard_repo`, `contratos_repo`, `templates_repo`, `fila_whatsapp_repo`).
4. **`services/`**: Regras de negócio e integrações externas (`buscar`, `cep`, `ia`, `ia_hunter`, `reunioes`, `whatsapp_bot`, `whatsapp_playwright`, `scraper_google_maps`).
5. **`routes/`**: Controllers HTTP finos focados em validação de entrada, chamada aos serviços/repositórios e serialização JSON.

### Frontend Desktop (`apps/desktop/src/`)
Organizado em **Feature-Sliced Design**:
1. **`app/`**: Roteamento com `React.lazy()` + `<Suspense>` (`routes.tsx`) e gate de autenticação (`App.tsx`).
2. **`shared/`**: Cliente HTTP centralizado (`httpClient.ts`), mapeadores (`leadMapper.ts`), tipos compartilhados (`lead.ts`) e layout (`AppShell`, `Sidebar`).
3. **`features/`**: Domínios autocontidos (`auth`, `busca`, `leads`, `agente`, `reunioes`, `contratos`, `dashboard`, `mensagens`, `automacoes`, `logs`).

---

## 4. Decisões Arquiteturais (ADRs)

### ADR-01: Monorepo simétrico com `npm workspaces` em `apps/`
- **Contexto**: Anteriormente, o código do app principal ficava espalhado na raiz enquanto backend e admin ficavam em subdiretórios.
- **Decisão**: Isolar os três aplicativos em `apps/desktop`, `apps/api` e `apps/admin`, utilizando `package.json` raiz como orquestrador via `npm workspaces`.
- **Benefício**: Raiz minimalista, `package-lock.json` único, scripts centralizados e build previsível para CI e Docker.

### ADR-02: Application Factory + Camada `repositories/` no Flask
- **Contexto**: Rotas HTTP continham SQL inline e inicialização acoplada ao `import app`, dificultando testes isolados.
- **Decisão**: Adotar `create_app(settings)` + `db.session()` + módulos dedicados em `repositories/`.
- **Benefício**: Testes automatizados rodam em paralelo/isolamento com SQLite em `tmp_path` sem tocar no banco local do usuário (`%APPDATA%\OlympusPainel`).

### ADR-03: `httpClient` explícito + Code Splitting no Frontend
- **Contexto**: Interceptar `window.fetch` globalmente dificultava rastrear chamadas externas vs internas, e o bundle inicial ultrapassava 2,4 MB.
- **Decisão**: Substituir o monkey-patch por `httpClient.ts` (`apiUrl`, `apiGet`, `apiPost`, `fetchJson`), adotar `React.lazy` nas rotas e `manualChunks` para `pdfmake`, `leaflet` e `react`.
- **Benefício**: Contratos de rede explícitos por feature e carregamento sob demanda de bibliotecas pesadas.

### ADR-04: Fallback Multi-Provedor de IA com Cooldown em Memória
- **Contexto**: Provedores gratuitos ou de alta demanda (`Gemini`, `Groq`, `NVIDIA Build`) sofrem limites de taxa (HTTP 429).
- **Decisão**: `services/ia.py` implementa `executar_com_fallback()` com janela de cooldown por provedor e parsing resiliente de JSON.
- **Benefício**: Alta disponibilidade para qualificação e atendimento do Agente SDR sem intervenção manual.
