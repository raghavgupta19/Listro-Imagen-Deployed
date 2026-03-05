# ─────────────────────────────────────────────────────────
# Listro Imagen — React / Vite Frontend
# Cloud Run · asia-south1 · served by Nginx
# ─────────────────────────────────────────────────────────

# ── Stage 1: build ────────────────────────────────────────
FROM node:20-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm ci

COPY . .

# Backend URLs are injected at build time so Vite can embed them.
# The deploy script passes these as --build-arg after deploying backends.
ARG VITE_API_URL
ARG VITE_PYTHON_API_URL
ENV VITE_API_URL=$VITE_API_URL
ENV VITE_PYTHON_API_URL=$VITE_PYTHON_API_URL

RUN npm run build

# ── Stage 2: serve ────────────────────────────────────────
FROM nginx:1.25-alpine AS server

# Copy built assets
COPY --from=builder /app/dist /usr/share/nginx/html

# Nginx config: SPA routing + port 8080 (Cloud Run default)
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Cloud Run requires the container to listen on $PORT (default 8080)
EXPOSE 8080

CMD ["nginx", "-g", "daemon off;"]
