# =============================================================================
# NetSentinel AI — Multi-stage Production Dockerfile
# =============================================================================

# ---- Stage 1: Base ----
FROM python:3.11-slim AS base

LABEL maintainer="NetSentinel Team"
LABEL description="NetSentinel AI — AI-based Network Attack Forecasting"

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
 build-essential \
 gcc \
 g++ \
 libpq-dev \
 libpcap-dev \
 tshark \
 curl \
 && rm -rf /var/lib/apt/lists/*

# Create non-root application user
RUN groupadd -r netsentinel && useradd -r -g netsentinel netsentinel

# Environment
ENV PYTHONUNBUFFERED=1 \
 PYTHONDONTWRITEBYTECODE=1 \
 PIP_NO_CACHE_DIR=1 \
 PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app


# ---- Stage 2: Dependencies ----
FROM base AS deps

# Install Python dependencies first (better layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# ---- Stage 3: Production ----
FROM deps AS production

# Copy application code
COPY api/ api/
COPY services/ services/
COPY training/ training/
COPY configs/ configs/

# Copy models directory (may be empty at build time, populated at runtime)
COPY models/ models/

# Create upload and logs directories with proper ownership
RUN mkdir -p /app/uploads/raw \
 /app/uploads/processed \
 /app/uploads/results \
 /app/logs \
 && chown -R netsentinel:netsentinel /app/uploads \
 && chown -R netsentinel:netsentinel /app/logs \
 && chown -R netsentinel:netsentinel /app/models

# Switch to non-root user
USER netsentinel

# Expose API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
 CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Run with uvicorn
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
