# BibleVerse — production Docker image.
#
# Multi-stage build: build dependencies in a fat image, copy the venv into a
# slim runtime image, run as non-root. Designed for `docker run` or k8s.
#
# Configuration comes from the git-ignored .env file (see .env.example):
#   docker compose up -d          # compose injects .env via env_file:
# or plain docker run:
#   docker run --env-file .env -p 8550:8550 -p 8551:8551 \
#                 -v bibleverse-data:/data \
#                 bibleverse:1.0.2
#
# .dockerignore keeps .env out of the build context, so secrets are never
# baked into image layers.
#
# The /healthz and /metrics endpoints are on port 8551 (the sidecar).
# Put nginx/Caddy in front of port 8550 for TLS termination.

# ─── build stage ─────────────────────────────────────────────────────────
FROM python:3.12-slim AS build
WORKDIR /src
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential && \
    rm -rf /var/lib/apt/lists/*
# v1.4.0 (readiness review R-07): install from the committed LOCK, so every
# deploy resolves the exact dependency tree that CI tested — a transitive
# bump can no longer change the container between two deploys.
COPY requirements.txt requirements.lock ./
RUN python -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir --upgrade pip && \
    /opt/venv/bin/pip install --no-cache-dir -r requirements.lock

# ─── runtime stage ───────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates && \
    rm -rf /var/lib/apt/lists/* && \
    useradd --create-home --uid 1000 bibleverse
COPY --from=build /opt/venv /opt/venv
WORKDIR /app
COPY . /app/
ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1 \
    BIBLEVERSE_DATA_DIR=/data \
    BIBLEVERSE_LOG_JSON=1
RUN mkdir -p /data && chown -R bibleverse:bibleverse /data /app
USER bibleverse
EXPOSE 8550 8551
VOLUME ["/data"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request, sys; \
        r = urllib.request.urlopen('http://127.0.0.1:8551/healthz', timeout=3); \
        sys.exit(0 if r.status == 200 else 1)"
CMD ["python", "main.py", "--web", "8550"]
