import time
from uuid import uuid4

from tests.conftest import bearer, make_token


def test_missing_and_garbage_token_return_401(client):
    """Запрос без токена или с мусором возвращает 401."""
    assert client.get("/api/auth/me").status_code == 401
    bad = bearer("not-a-jwt")
    assert client.get("/api/auth/me", headers=bad).status_code == 401


def test_expired_token_returns_401(client):
    """Истекший токен возвращает 401."""
    past = int(time.time()) - 3600
    token = make_token(str(uuid4()), "e@test.kz", ["student"], iat=past - 300, exp=past)
    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401


def test_wrong_issuer_returns_401(client):
    """Токен с чужим issuer возвращает 401."""
    token = make_token(str(uuid4()), "e@test.kz", ["student"], iss="http://evil-issuer.com")
    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401


def test_wrong_audience_returns_401(client):
    """Токен с чужой аудиторией (aud) возвращает 401."""
    token = make_token(str(uuid4()), "e@test.kz", ["student"], aud="other-api")
    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401


def test_wrong_signing_key_returns_401(client):
    """Токен, подписанный чужим приватным ключом, возвращает 401."""
    token = make_token(str(uuid4()), "e@test.kz", ["student"], use_wrong_key=True)
    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401


def test_no_app_role_returns_403(client):
    """Токен без разрешенных ролей приложения возвращает 403."""
    token = make_token(str(uuid4()), "x@test.kz", [])
    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 403


def test_student_get_me_syncs_user(client):
    """При валидном токене студент получает свой профиль и синхронизируется в БД."""
    token = make_token(str(uuid4()), "student@demo.kz", ["student"], name="Демо Студент")
    res = client.get("/api/auth/me", headers=bearer(token))
    assert res.status_code == 200
    data = res.json()
    assert data["email"] == "student@demo.kz"
    assert data["role"] == "student"


def test_student_creating_test_returns_403(client):
    """Студент не имеет права создавать тест (403 Forbidden)."""
    token = make_token(str(uuid4()), "student@demo.kz", ["student"])
    res = client.post(
        "/api/tests",
        json={"title": "Попытка студента", "topic": "Тест"},
        headers=bearer(token),
    )
    assert res.status_code == 403


def test_teacher_can_create_test_returns_201(client):
    """Преподаватель может успешно создать тест (201 Created)."""
    token = make_token(str(uuid4()), "teacher@demo.kz", ["teacher"], name="Демо Мұғалім")
    res = client.post(
        "/api/tests",
        json={"title": "Тест от преподавателя", "topic": "IT"},
        headers=bearer(token),
    )
    assert res.status_code == 201
    assert res.json()["title"] == "Тест от преподавателя"


def test_teacher_accessing_users_returns_403(client):
    """Преподаватель не имеет доступа к административному списку пользователей (403)."""
    token = make_token(str(uuid4()), "teacher@demo.kz", ["teacher"])
    assert client.get("/api/users", headers=bearer(token)).status_code == 403


def test_admin_accessing_users_returns_200(client):
    """Администратор имеет доступ к списку пользователей (200 OK)."""
    token = make_token(str(uuid4()), "admin@demo.kz", ["admin"], name="Демо Әкімші")
    res = client.get("/api/users", headers=bearer(token))
    assert res.status_code == 200
    assert isinstance(res.json(), list)
