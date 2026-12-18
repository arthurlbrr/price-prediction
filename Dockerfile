FROM python:3.12-slim

# libgomp1 : requis par LightGBM
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* && useradd --create-home app
COPY --from=ghcr.io/astral-sh/uv:0.12.11 /uv /bin/uv

WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH"
# dépendances avant le code : Docker ne les réinstalle que si elles changent
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-default-groups --no-cache

# le modèle sauvegardé a besoin des classes de src/modele.py
COPY src/__init__.py src/modele.py src/
COPY api/ api/
COPY modeles/ modeles/

USER app
EXPOSE 8000
# l'hébergeur impose son port par la variable PORT
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
