from uuid import uuid4

from tests.conftest import bearer, make_token


def test_create_and_manage_test(client):
    teacher_token = make_token(str(uuid4()), "teacher@demo.kz", ["teacher"], name="Демо Мұғалім")
    auth_header = bearer(teacher_token)

    # 1. POST /api/tests -> 201
    create_res = client.post(
        "/api/tests",
        json={"title": "Python негіздері", "topic": "Бағдарламалау"},
        headers=auth_header,
    )
    assert create_res.status_code == 201
    test_id = create_res.json()["id"]

    # 2. GET /api/tests/{id} -> 200
    get_res = client.get(f"/api/tests/{test_id}", headers=auth_header)
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "Python негіздері"

    # 3. PATCH /api/tests/{id} -> 200
    patch_res = client.patch(
        f"/api/tests/{test_id}",
        json={"topic": "Python"},
        headers=auth_header,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["topic"] == "Python"
    assert patch_res.json()["title"] == "Python негіздері"

    # 4. Валидация длины title < 3 -> 422
    invalid_res = client.post(
        "/api/tests",
        json={"title": "ab"},
        headers=auth_header,
    )
    assert invalid_res.status_code == 422

    # 5. GET несуществующего теста -> 404
    not_found_res = client.get("/api/tests/9999", headers=auth_header)
    assert not_found_res.status_code == 404

    # 6. DELETE /api/tests/{id} -> 204
    del_res = client.delete(f"/api/tests/{test_id}", headers=auth_header)
    assert del_res.status_code == 204

    # 7. GET после удаления -> 404
    after_del = client.get(f"/api/tests/{test_id}", headers=auth_header)
    assert after_del.status_code == 404
