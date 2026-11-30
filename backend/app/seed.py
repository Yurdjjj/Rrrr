"""
Скрипт первоначального наполнения базы данных демо-данными (app.seed).
Создает 3 демо-пользователей (teacher, student, admin) с legacy keycloak_id
и 1 стартовый демонстрационный тест.
"""
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.test import Test
from app.models.user import User


def seed_data() -> None:
    db = SessionLocal()
    try:
        demo_users = [
            {
                "keycloak_id": "legacy-1",
                "email": "teacher@demo.kz",
                "full_name": "Демо Преподаватель",
                "role": "teacher",
            },
            {
                "keycloak_id": "legacy-2",
                "email": "student@demo.kz",
                "full_name": "Демо Студент",
                "role": "student",
            },
            {
                "keycloak_id": "legacy-3",
                "email": "admin@demo.kz",
                "full_name": "Демо Администратор",
                "role": "admin",
            },
        ]

        users_by_role = {}
        for user_info in demo_users:
            stmt = select(User).where(User.email == user_info["email"])
            existing = db.scalar(stmt)
            if not existing:
                new_user = User(
                    keycloak_id=user_info["keycloak_id"],
                    email=user_info["email"],
                    full_name=user_info["full_name"],
                    role=user_info["role"],
                )
                db.add(new_user)
                db.commit()
                db.refresh(new_user)
                print(f"✓ Создан пользователь: {new_user.email} [{new_user.role}]")
                users_by_role[new_user.role] = new_user
            else:
                print(f"• Пользователь уже существует: {existing.email}")
                users_by_role[existing.role] = existing

        # Стартовый демо-тест
        teacher = users_by_role.get("teacher")
        if teacher:
            stmt = select(Test).where(Test.title == "Основы Python")
            existing_test = db.scalar(stmt)
            if not existing_test:
                test = Test(
                    title="Основы Python",
                    topic="Программирование",
                    owner_id=teacher.id,
                    is_published=True,
                )
                db.add(test)
                db.commit()
                db.refresh(test)
                print(f"✓ Создан стартовый тест: '{test.title}' (ID={test.id})")
            else:
                print(f"• Демо-тест уже существует: '{existing_test.title}'")

        print("\nSeed: демо-деректер дайын — teacher@demo.kz, student@demo.kz, admin@demo.kz")
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
