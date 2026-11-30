from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

NEW = {"email": "aru@example.com", "full_name": "Ару Сәрсен", "password": "qwerty-123"}


def test_register_hides_password():
    r = client.post("/api/auth/register", json=NEW)
    assert r.status_code == 201
    assert "password" not in r.text
    data = r.json()
    assert data["email"] == NEW["email"]
    assert "password_hash" not in data


def test_duplicate_email_returns_409():
    client.post("/api/auth/register", json=NEW)
    assert client.post("/api/auth/register", json=NEW).status_code == 409


def test_login_checks_password():
    client.post("/api/auth/register", json=NEW)
    ok = client.post("/api/auth/login", json={"email": NEW["email"], "password": "qwerty-123"})
    bad = client.post("/api/auth/login", json={"email": NEW["email"], "password": "wrong-pass"})
    assert ok.status_code == 200
    assert bad.status_code == 401
