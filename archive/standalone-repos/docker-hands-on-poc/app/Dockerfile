# =============================================================================
# Lab 02/03 - the optimized single-stage Dockerfile (used by Compose in Lab 06)
# Build:  docker build -t docker-poc:1.0 .
# Run:    docker run -d -p 5000:5000 --name web docker-poc:1.0
# =============================================================================

# 1) Small, pinned base image. Pinning the tag makes builds reproducible.
FROM python:3.12-slim

# 2) Metadata (visible with `docker inspect`). OCI standard labels.
LABEL org.opencontainers.image.title="docker-hands-on-poc" \
      org.opencontainers.image.description="Sample Flask app for Docker learning labs"

# 3) Python runtime settings:
#    PYTHONDONTWRITEBYTECODE -> no .pyc files in the image
#    PYTHONUNBUFFERED        -> logs appear immediately in `docker logs`
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=1.0.0 \
    DATA_DIR=/data \
    PORT=5000

WORKDIR /app

# 4) Copy ONLY the dependency list first. This layer (and the pip layer below)
#    is reused from cache until requirements.txt changes -> much faster rebuilds.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5) Create an unprivileged user and the data directory it owns.
RUN useradd --create-home --uid 1000 appuser \
 && mkdir -p /data && chown appuser:appuser /data

# 6) Now copy the source code (changes often -> placed last).
COPY --chown=appuser:appuser app.py .

USER appuser

# 7) Documentation only: tells readers/tools which port the app listens on.
#    Publishing still requires `-p host:container` at run time.
EXPOSE 5000

# 8) Docker marks the container healthy/unhealthy based on this command.
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health').status==200 else 1)"

# 9) Exec form (JSON array) -> gunicorn is PID 1 and receives SIGTERM on `docker stop`.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
