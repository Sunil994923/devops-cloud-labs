"""Unit tests - run with:  pytest -v   (from the app/ folder)"""

import pytest

import app as app_module


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "DATA_DIR", tmp_path)
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


def test_index_returns_greeting(client):
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["message"] == "Hello from Docker!"
    assert "hostname" in body


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_visits_without_redis_returns_503(client, monkeypatch):
    monkeypatch.setattr(app_module, "get_redis", lambda: None)
    assert client.get("/visits").status_code == 503


def test_visits_with_fake_redis(client, monkeypatch):
    class FakeRedis:
        def __init__(self):
            self.n = 0

        def incr(self, _key):
            self.n += 1
            return self.n

    fake = FakeRedis()
    monkeypatch.setattr(app_module, "get_redis", lambda: fake)
    client.get("/visits")
    assert client.get("/visits").get_json()["visits"] == 2


def test_notes_are_persisted_to_data_dir(client, tmp_path):
    assert client.post("/notes", json={"text": "hello volume"}).status_code == 201
    notes = client.get("/notes").get_json()["notes"]
    assert len(notes) == 1 and notes[0].endswith("hello volume")
    assert (tmp_path / "notes.txt").exists()


def test_empty_note_rejected(client):
    assert client.post("/notes", json={}).status_code == 400
