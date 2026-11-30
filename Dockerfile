FROM python:3.13-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /uvx /bin/
WORKDIR /workspace
ENV UV_LINK_MODE=copy
ENV ETL_PROJECT_ROOT=/workspace
ENV PATH="/workspace/.venv/bin:$PATH"
COPY pyproject.toml uv.lock .python-version ./
COPY app ./app
COPY scripts ./scripts
COPY alembic.ini ./
COPY migrations ./migrations
COPY data ./data
COPY sql ./sql

FROM base AS tests
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --extra dev --no-editable
COPY tests ./tests
CMD ["python", "-m", "pytest", "-q", "--junitxml=/workspace/test-results/pytest.xml"]

FROM base AS runtime
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --no-editable
EXPOSE 8000
CMD ["sh", "-c", "python -m scripts.init_db && uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1"]
