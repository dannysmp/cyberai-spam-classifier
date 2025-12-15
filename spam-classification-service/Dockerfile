# =============================================================================
# Spam Classification Service — Dockerfile
# =============================================================================
# Purpose
# --------
# Defines a reproducible, minimal, and secure container image for the Spam Classification Service.
#
# Design Principles
# -----------------
# - Deterministic build: dependencies and base image are version pinned.
# - Separation of concerns: code and dependencies are isolated.
# - Security: runs as a non-root user and never embeds secrets.
#
# Usage
# -----
# Build the image:
#   docker build -t spam-classification-service:latest .
#
# Run:
#   docker run --rm \
#     --env-file .env \
#     -p 8000:8000 \
#     spam-classification-service:latest
#
# Notes
# -----
# - Do not bake secrets into the image. Prefer environment variables or
#   an external secrets manager.
# =============================================================================

# -----------------------------------------------------------------------------
# Base image
# -----------------------------------------------------------------------------
# Use a slim Python base to reduce attack surface and image size.
ARG PYTHON_VERSION=3.11-slim-bookworm
FROM python:${PYTHON_VERSION} AS runtime

# -----------------------------------------------------------------------------
# Environment hardening and Python ergonomics
# -----------------------------------------------------------------------------
# - Prevent Python from writing .pyc files to disk.
# - Enable unbuffered output for immediate log flushing.
# - Disable pip cache to save space and ensure deterministic builds.
# - Suppress root-user warnings from pip during Docker builds.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_ROOT_USER_ACTION=ignore

# Define non-root runtime user and group for better security posture.
ARG APP_USER=appuser
ARG APP_UID=10001
ARG APP_GID=10001

# Install minimal OS packages and create the secure runtime user.
RUN set -eux; \
    apt-get update; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        tini \
        libgomp1 \
    ; \
    rm -rf /var/lib/apt/lists/*; \
    groupadd -g "${APP_GID}" "${APP_USER}"; \
    useradd -m -u "${APP_UID}" -g "${APP_GID}" -s /bin/bash "${APP_USER}"

# -----------------------------------------------------------------------------
# Working directory and dependency installation
# -----------------------------------------------------------------------------
WORKDIR /spam-classification-service

# Copy dependency manifest first to leverage Docker layer caching.
COPY requirements.txt ./requirements.txt

# Add the application root to PYTHONPATH for predictable imports.
ENV PYTHONPATH=/spam-classification-service

# Install Python dependencies with caching disabled to minimize image size.
# All versions are pinned in requirements.txt for deterministic builds.
RUN set -eux; \
    pip install --no-cache-dir --upgrade pip wheel; \
    pip install --no-cache-dir -r requirements.txt;

# -----------------------------------------------------------------------------
# Copy application source
# -----------------------------------------------------------------------------
# Copy all service files into the container.
COPY . .

# Create writable directories for caches and test artifacts.
RUN mkdir -p /spam-classification-service/.pytest_cache \
        /spam-classification-service/.cache \
    && chown -R ${APP_UID}:${APP_GID} /spam-classification-service/.pytest_cache \
        /spam-classification-service/.cache

# -----------------------------------------------------------------------------
# Runtime configuration
# -----------------------------------------------------------------------------
# Default environment variables for logging and model hub behavior.
ENV LOG_LEVEL=INFO \
    HF_HUB_DISABLE_PROGRESS_BARS=1 \
    TQDM_DISABLE=1 \
    HF_HUB_ENABLE_TELEMETRY=0

# -----------------------------------------------------------------------------
# Network and runtime
# -----------------------------------------------------------------------------
# Expose the HTTP port used by the FastAPI service.
EXPOSE 8000

# -----------------------------------------------------------------------------
# Runtime security
# -----------------------------------------------------------------------------
# Enforce execution as a non-root user to reduce privilege risks.
USER ${APP_USER}:${APP_USER}

# -----------------------------------------------------------------------------
# Entrypoint and execution command
# -----------------------------------------------------------------------------
# Use tini as the container init process to handle signal forwarding and zombies.
ENTRYPOINT ["/usr/bin/tini", "--"]

# Start the Web API service on port 8000 as the default behavior.
CMD ["python", "app.py"]
