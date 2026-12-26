# The API, the event relay and consumer, the worker and the migrations: one image, different commands.
# Digests: refresh them together with a security update of the base image.
FROM python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0 AS builder
COPY --from=ghcr.io/astral-sh/uv:0.14@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f /uv /usr/local/bin/uv
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never UV_PROJECT_ENVIRONMENT=/opt/venv
WORKDIR /build
COPY pyproject.toml uv.lock README.md ./
COPY apps/api apps/api
COPY apps/worker apps/worker
RUN uv sync --frozen --no-dev --all-packages --no-editable

FROM python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0
RUN groupadd -g 10001 app && useradd -u 10001 -g app -s /bin/false -M app
COPY --from=builder /opt/venv /opt/venv
WORKDIR /app
COPY apps/api/migrations migrations
COPY apps/api/alembic.ini alembic.ini
ENV PATH=/opt/venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 ENVIRONMENT=production
USER 10001:10001
EXPOSE 8000
# No access log: the address of a calendar link holds its secret.
CMD ["uvicorn", "tajrobe_api.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--no-access-log"]
