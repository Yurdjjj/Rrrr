from fastapi.testclient import TestClient

from app.core.database import SessionLocal
from app.main import app
from app.models.user import User

client = TestClient(app)


def test_create_and_manage_test():
    # Создаем преподавателя для привязки теста
    with SessionLocal() as db:
        teacher = User(email="teacher@demo.kz", full_name="Демо Преподаватель", role="teacher")
        db.add(teacher)
        db.commit()

    # 1. POST /api/tests -> 201
    create_res = client.post(
        "/api/tests",
        json={"title": "Python негіздері", "topic": "Бағдарламалау"},
    )
    assert create_res.status_code == 201
    test_id = create_res.json()["id"]

    # 2. GET /api/tests/{id} -> 200
    get_res = client.get(f"/api/tests/{test_id}")
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "Python негіздері"

    # 3. PATCH /api/tests/{id} -> 200
    patch_res = client.patch(f"/api/tests/{test_id}", json={"topic": "Python"})
    assert patch_res.status_code == 200
    assert patch_res.json()["topic"] == "Python"
    assert patch_res.json()["title"] == "Python негіздері"

    # 4. Валидация длины title < 3 -> 422
    invalid_res = client.post("/api/tests", json={"title": "ab"})
    assert invalid_res.status_code == 422

    # 5. GET несуществующего теста -> 404
    not_found_res = client.get("/api/tests/9999")
    assert not_found_res.status_code == 404

    # 6. DELETE /api/tests/{id} -> 204
    del_res = client.delete(f"/api/tests/{test_id}")
    assert del_res.status_code == 204

    # 7. GET после удаления -> 404
    after_del = client.get(f"/api/tests/{test_id}")
    assert after_del.status_code == 404
