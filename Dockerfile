# syntax=docker/dockerfile:1
# The Streamable HTTP server (stdio needs no image: clients start it as a process).
ARG PYTHON_VERSION=3.14
FROM ghcr.io/astral-sh/uv:0.11.3 AS uv
FROM python:${PYTHON_VERSION}-slim-trixie AS build
COPY --from=uv /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never UV_PROJECT_ENVIRONMENT=/app/.venv
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev --no-editable

FROM python:${PYTHON_VERSION}-slim-trixie
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
COPY config ./config
ENV PATH=/app/.venv/bin:$PATH PYTHONUNBUFFERED=1 APP_ENV=prod TRANSPORT=streamable-http
USER 10001
EXPOSE 8000
CMD ["python", "-m", "sk_ai_mcp_server"]
