"""
Prometheus metrics (the "RED" method: Rate, Errors, Duration).

Prometheus scrapes GET /metrics every few seconds and stores the numbers as
time series. Grafana then draws dashboards and Prometheus can raise alerts.
"""

from prometheus_client import Counter, Gauge, Histogram, Info

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5),
)
TASKS = Gauge("app_tasks_total", "Number of tasks currently stored")
APP_INFO = Info("app", "Application build information")
