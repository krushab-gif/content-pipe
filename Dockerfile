# bookworm on purpose: Debian 12 is an officially supported target for `playwright install --with-deps`.
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# libreoffice-writer: .docx -> .pdf for the preview
# poppler-utils:      .pdf -> page images for the preview
# fonts:              metric-compatible with Calibri/Cambria so the preview matches Word
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libreoffice-writer \
        poppler-utils \
        fonts-liberation \
        fonts-crosextra-carlito \
        fonts-crosextra-caladea \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Chromium for the sign-in and screenshot steps. Installed to a shared path so the
# non-root user below can use it (the default path is under /root).
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
RUN playwright install --with-deps chromium \
    && chmod -R a+rX /ms-playwright \
    && rm -rf /var/lib/apt/lists/*

COPY app ./app
COPY prompts ./prompts

# uid 1000 matches the default user on most Linux hosts, so the bind-mounted
# ./output and ./state folders stay writable without running as root.
RUN useradd --uid 1000 --create-home appuser \
    && mkdir -p /data/output /data/state \
    && chown -R appuser /data
USER appuser

ENV OUTPUT_DIR=/data/output \
    STATE_DIR=/data/state

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/status', timeout=4)"

CMD ["uvicorn", "--factory", "app.main:create_app", "--host", "0.0.0.0", "--port", "8000"]
