# syntax=docker/dockerfile:1
# One image, two processes: web (default CMD) and worker (command override in compose).

# ---- build stage: compile wheels once, keep compilers out of the final image ----
FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

# ---- runtime stage ----
FROM python:3.12-slim AS runtime
ARG APP_VERSION=0.1.0
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=${APP_VERSION} \
    UPLOAD_DIR=/data/uploads

RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --home-dir /app --shell /usr/sbin/nologin app

WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels

COPY gunicorn.conf.py ./
COPY sampleapp ./sampleapp

# A new named volume mounted here copies this ownership, so the non-root user can write.
RUN mkdir -p /data/uploads && chown -R app:app /data
USER app

EXPOSE 8000
CMD ["gunicorn", "-c", "gunicorn.conf.py", "sampleapp.web:create_app()"]
