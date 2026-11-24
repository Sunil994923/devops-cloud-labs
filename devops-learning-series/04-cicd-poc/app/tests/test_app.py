import pytest

import app as app_module


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.delenv("APP_BROKEN", raising=False)
    flask_app = app_module.create_app()
    flask_app.config["TESTING"] = True
    return flask_app.test_client()


def test_index_contains_build_metadata(client):
    body = client.get("/").get_json()
    assert body["service"] == "cicd-demo-app"
    assert {"version", "git_commit", "build"} <= body.keys()


def test_health_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_ready_ok(client):
    assert client.get("/ready").status_code == 200


def test_list_items(client):
    body = client.get("/api/items").get_json()
    assert body["count"] == 3
    assert body["items"][0]["name"] == "Laptop"


def test_get_item(client):
    assert client.get("/api/items/2").get_json()["name"] == "Monitor"


def test_unknown_item_returns_404(client):
    assert client.get("/api/items/99").status_code == 404


def test_metrics_exposed(client):
    client.get("/api/items")
    assert b"inventory_requests_total" in client.get("/metrics").data


def test_broken_release_fails_health(client, monkeypatch):
    monkeypatch.setenv("APP_BROKEN", "true")
    assert client.get("/health").status_code == 500
    assert client.get("/ready").status_code == 503
