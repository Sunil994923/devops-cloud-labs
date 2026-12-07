import pytest

from app import add, app, divide


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_add():
    assert add(2, 3) == 5


def test_divide():
    assert divide(6, 3) == 2


def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(1, 0)


def test_index(client):
    body = client.get("/").get_json()
    assert body["service"] == "jenkins-demo-app"


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_api_add(client):
    assert client.get("/api/add?a=2&b=3").get_json() == {"result": 5.0}


def test_api_divide_by_zero_returns_400(client):
    assert client.get("/api/divide?a=1&b=0").status_code == 400


def test_api_rejects_non_numbers(client):
    assert client.get("/api/add?a=x&b=1").status_code == 400
