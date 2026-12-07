# ==========================================
# STAGE 1: Compilação dos Frontends (Workspaces)
# ==========================================
FROM node:22-alpine AS build-frontends
WORKDIR /app

COPY package.json package-lock.json ./
COPY apps/desktop/package.json ./apps/desktop/package.json
COPY apps/admin/package.json ./apps/admin/package.json
RUN npm ci --ignore-scripts

# 1. Compila o Painel Desktop/Web (@olympus/desktop)
COPY apps/desktop/index.html apps/desktop/tsconfig.json apps/desktop/tsconfig.app.json apps/desktop/tsconfig.node.json apps/desktop/vite.config.ts ./apps/desktop/
COPY apps/desktop/src ./apps/desktop/src
COPY apps/desktop/public ./apps/desktop/public
RUN npm run build

# 2. Compila o Painel Admin (olympus-admin)
COPY apps/admin/index.html apps/admin/tsconfig.json apps/admin/vite.config.ts ./apps/admin/
COPY apps/admin/src ./apps/admin/src
RUN npm run build:admin

# ==========================================
# STAGE 2: API Python (Flask + Waitress)
# ==========================================
FROM python:3.12-slim AS runner

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080 \
    OLYMPUS_LOG_LEVEL=INFO

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY apps/api/requirements.txt ./apps/api/requirements.txt
RUN pip install --no-cache-dir -r ./apps/api/requirements.txt \
    && playwright install --with-deps chromium || true

COPY apps/api/ ./apps/api/
COPY --from=build-frontends /app/apps/desktop/dist ./apps/desktop/dist
COPY --from=build-frontends /app/apps/admin/dist ./apps/admin/dist

RUN mkdir -p /root/.OlympusPainel/uploads

EXPOSE 8080

WORKDIR /app/apps/api
CMD ["python", "app.py"]
