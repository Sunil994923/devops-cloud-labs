import pytest

from app import create_app
from config import Config


def make_client(**env):
    base = {"APP_ENV": "dev", "LOG_FORMAT": "text"}
    base.update(env)
    app = create_app(Config(base))
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture()
def client():
    return make_client(ENABLE_DEBUG_ENDPOINTS="true", MAX_TASKS="2")


def test_index(client):
    body = client.get("/").get_json()
    assert body["message"] == "Task Tracker API"
    assert body["environment"] == "dev"


def test_feature_flag_changes_greeting():
    body = make_client(FEATURE_NEW_GREETING="true").get("/").get_json()
    assert "NEW" in body["message"]


def test_health_and_ready(client):
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200


def test_request_id_header_propagated(client):
    resp = client.get("/health", headers={"X-Request-ID": "abc123"})
    assert resp.headers["X-Request-ID"] == "abc123"


def test_create_and_list_tasks(client):
    assert client.post("/api/tasks", json={"title": "learn k8s"}).status_code == 201
    body = client.get("/api/tasks").get_json()
    assert body["count"] == 1 and body["tasks"][0]["title"] == "learn k8s"


def test_task_validation_and_limit(client):
    assert client.post("/api/tasks", json={}).status_code == 400
    client.post("/api/tasks", json={"title": "a"})
    client.post("/api/tasks", json={"title": "b"})
    assert client.post("/api/tasks", json={"title": "c"}).status_code == 409


def test_metrics_endpoint(client):
    client.get("/")
    text = client.get("/metrics").get_data(as_text=True)
    assert "http_requests_total" in text


def test_simulated_error_returns_500(client):
    resp = client.get("/api/simulate/error")
    assert resp.status_code == 500
    assert "request_id" in resp.get_json()


def test_readiness_toggle(client):
    client.post("/api/simulate/not-ready")
    assert client.get("/ready").status_code == 503


def test_debug_endpoints_absent_by_default():
    assert make_client().get("/api/simulate/error").status_code == 404


def test_config_endpoint_hides_secret():
    body = make_client(SECRET_KEY="super-secret-value-123").get("/api/config").get_json()
    assert body["secret_key_set"] is True
    assert "super-secret-value-123" not in str(body)
