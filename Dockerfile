# =============================================================================
# Dockerfile for Django web server
# =============================================================================
#
# Build stages:
#   1. base     - System dependencies and uv setup
#   2. builder  - Install Python dependencies
#   3. prod     - Production image (minimal, no dev deps)
#   4. dev      - Development image (includes dev deps, hot reload)
#
# Usage:
#   Production:  docker build --target prod -t blitzninja:prod .
#   Development: docker build --target dev -t blitzninja:dev .
#
# Note: Static files are served from S3 in production.
#       Run `python src/manage.py collectstatic` during deployment to upload to S3.
#
# =============================================================================

# -----------------------------------------------------------------------------
# Stage 1: Base image with system dependencies
# -----------------------------------------------------------------------------
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libvips-dev \
    default-libmysqlclient-dev \
    pkg-config \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# -----------------------------------------------------------------------------
# Stage 2: Builder - Install dependencies
# -----------------------------------------------------------------------------
FROM base AS builder

COPY pyproject.toml uv.lock* ./

RUN uv sync --frozen --no-dev --no-install-project

# -----------------------------------------------------------------------------
# Stage 3: Production image
# -----------------------------------------------------------------------------
FROM base AS prod

RUN groupadd --gid 1000 appgroup \
    && useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv

COPY --chown=appuser:appgroup pyproject.toml ./
COPY --chown=appuser:appgroup src ./src

ENV PATH="/app/.venv/bin:$PATH" \
    DJANGO_ENV=prod \
    PYTHONPATH=/app/src

USER appuser

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/docs || exit 1

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "4", \
     "--threads", "2", \
     "--timeout", "30", \
     "--chdir", "/app/src", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]

# -----------------------------------------------------------------------------
# Stage 4: Development image
# -----------------------------------------------------------------------------
FROM base AS dev

WORKDIR /app

COPY pyproject.toml uv.lock* ./

RUN uv sync --frozen

COPY src ./src

ENV PATH="/app/.venv/bin:$PATH" \
    DJANGO_ENV=local \
    PYTHONPATH=/app/src

EXPOSE 8000

CMD ["python", "src/manage.py", "runserver", "0.0.0.0:8000"]
