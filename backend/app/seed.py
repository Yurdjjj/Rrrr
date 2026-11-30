"""
Скрипт первоначального наполнения базы данных демо-данными (app.seed).
Создает 3 демо-пользователей (teacher, student, admin) без паролей
и 1 стартовый демонстрационный тест.
"""
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.test import Test
from app.models.user import User


def seed_data() -> None:
    db = SessionLocal()
    try:
        # 1. Демо-пользователи (без паролей: password_hash=None)
        demo_users = [
            {
                "email": "teacher@demo.kz",
                "full_name": "Демо Преподаватель",
                "role": "teacher",
            },
            {
                "email": "student@demo.kz",
                "full_name": "Демо Студент",
                "role": "student",
            },
            {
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
                    email=user_info["email"],
                    full_name=user_info["full_name"],
                    role=user_info["role"],
                    password_hash=None,
                )
                db.add(new_user)
                db.commit()
                db.refresh(new_user)
                print(f"✓ Создан пользователь: {new_user.email} [{new_user.role}]")
                users_by_role[new_user.role] = new_user
            else:
                print(f"• Пользователь уже существует: {existing.email}")
                users_by_role[existing.role] = existing

        # 2. Один стартовый демо-тест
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
