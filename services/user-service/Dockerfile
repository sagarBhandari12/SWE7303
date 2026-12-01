# syntax=docker/dockerfile:1
# Multi-stage build: dependencies are compiled in a builder stage so the final
# image contains no build tools, which shrinks it and its attack surface
# (NIST SP 800-190; Docker "Building best practices").

FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim AS runtime
# APP_VERSION is passed by Jenkins (the Git commit SHA) and reported by /health,
# so the version running in ECS can be traced back to an exact commit.
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
LABEL org.opencontainers.image.revision=${APP_VERSION}

# Changes daily (set by Jenkins), so this layer is never served stale from the
# build cache: Jenkins build #14 shipped last week's packages because of it.
ARG SECURITY_PATCH_DATE=unset
# Apply Debian security updates at build time (Trivy found a fixable HIGH CVE
# in libzstd1 in the published base image), then create an unprivileged user.
RUN echo "patch level ${SECURITY_PATCH_DATE}" && apt-get update && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 appuser
WORKDIR /srv
COPY --from=builder /install /usr/local
COPY app ./app
USER appuser

EXPOSE 8000
# Container-level health check (used by Docker Compose and by ECS when the
# task definition enables it). It calls the same /health endpoint as the ALB.
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).status == 200 else 1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--proxy-headers"]
