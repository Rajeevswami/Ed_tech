# ── Base ─────────────────────────────────────────────────────
FROM python:3.11-slim

LABEL maintainer="rajeevswami35@gmail.com"
LABEL description="EdTech Platform — Django + Channels + Celery"

# Prevent .pyc files and buffering (important for Render log streaming)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# Tell Django which settings to use
ENV DJANGO_SETTINGS_MODULE=config.settings

WORKDIR /app

# ── System dependencies ───────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ── Python dependencies ───────────────────────────────────────
# Copy only requirements first so Docker layer cache reuses this
# step when only code files change (faster rebuilds)
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ── Application code ──────────────────────────────────────────
COPY . .

# ── Pre-create dirs so WhiteNoise and media don't warn ───────
RUN mkdir -p staticfiles media logs

# ── Collect static files (needs a dummy SECRET_KEY) ──────────
# SECRET_KEY is only needed at build time for collectstatic.
# The real key is injected at runtime via Render env vars.
RUN SECRET_KEY=build-time-placeholder \
    DEBUG=False \
    python manage.py collectstatic --noinput

EXPOSE 8000

# ── Healthcheck ───────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/healthz/ || exit 1

# ── Start command ─────────────────────────────────────────────
# migrate + daphne. Render's "Start Command" overrides this.
CMD ["sh", "-c", "python manage.py migrate --noinput && daphne -b 0.0.0.0 -p 8000 config.asgi:application"]
