"""gunicorn settings, overridable with environment variables."""
import os

bind = "0.0.0.0:8000"
workers = int(os.getenv("WEB_WORKERS", "2"))
threads = int(os.getenv("WEB_THREADS", "4"))
worker_class = "gthread"
# With gthread workers this is a worker-liveness timeout (a hung worker PROCESS is restarted);
# it does NOT cap the duration of a single request. The per-request limit in this stack is
# the proxy's read_timeout (130 s, platform/caddy/common.caddy). See docs/14.
timeout = int(os.getenv("GUNICORN_TIMEOUT", "120"))
graceful_timeout = 20
accesslog = None  # the app writes its own JSON access log
errorlog = "-"
forwarded_allow_ips = "*"  # only the proxy can reach this port (internal Docker network)
