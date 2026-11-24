# Same pattern as docker-hands-on-poc Lab 08: tests run inside the build.
ARG PYTHON_VERSION=3.12

FROM python:${PYTHON_VERSION}-slim AS test
WORKDIR /src
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . .
RUN flake8 --max-line-length 120 . && python -m pytest -q

FROM python:${PYTHON_VERSION}-slim AS runtime
ARG APP_VERSION=1.0.0
ARG GIT_COMMIT=unknown
LABEL org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.revision="${GIT_COMMIT}" \
      org.opencontainers.image.title="devops-hands-on-poc"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 APP_VERSION=${APP_VERSION}
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 1000 appuser
COPY --from=test --chown=appuser:appuser /src/app.py /src/config.py /src/logging_config.py /src/metrics.py ./
USER appuser
EXPOSE 5000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health').status==200 else 1)"
# 1 worker + threads: prometheus_client keeps metrics in process memory, so a single
# process keeps /metrics consistent (multi-process needs PROMETHEUS_MULTIPROC_DIR).
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app:create_app()"]
