from app.model.User import User
from app.model.Role import Role
from app.database.connection import get_connection
from datetime import datetime
import uuid

class UserRepository:

    def get_by_telegram_id(self, telegram_id: int) -> User | None:
        conn = get_connection()
        row = conn.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)).fetchone()
        conn.close()
        if row:
            return User(
                id=row["id"],
                telegram_id=row["telegram_id"],
                role=Role(row["role"]),
                username=row["username"] or "",
                first_name=row["first_name"] or "",
                last_name=row["last_name"] or "",
                added_at=datetime.fromisoformat(row["added_at"])
            )
        return None

    def save(self, user: User):
        conn = get_connection()
        conn.execute("""
            INSERT OR REPLACE INTO users (id, telegram_id, role, username, first_name, last_name, added_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user.id, user.telegram_id, user.role.value, user.username,
            user.first_name, user.last_name, user.added_at.isoformat()
        ))
        conn.commit()
        conn.close()

    def is_admin(self, telegram_id: int) -> bool:
        user = self.get_by_telegram_id(telegram_id)
        return user is not None and user.role in [Role.ADMIN, Role.SUPERADMIN]

    def is_student(self, telegram_id: int) -> bool:
        # In this bot, admins and superadmins are also considered students (authorized users)
        user = self.get_by_telegram_id(telegram_id)
        return user is not None and user.role in [Role.STUDENT, Role.ADMIN, Role.SUPERADMIN]

    def add_admin(self, telegram_id: int):
        user = self.get_by_telegram_id(telegram_id)
        if user:
            user.role = Role.ADMIN
            self.save(user)
        else:
            new_user = User(id=str(uuid.uuid4()), telegram_id=telegram_id, role=Role.ADMIN)
            self.save(new_user)

    def add_student(self, telegram_id: int):
        user = self.get_by_telegram_id(telegram_id)
        if not user:
            new_user = User(id=str(uuid.uuid4()), telegram_id=telegram_id, role=Role.STUDENT)
            self.save(new_user)
        elif user.role not in [Role.ADMIN, Role.SUPERADMIN]:
            user.role = Role.STUDENT
            self.save(user)

    def remove_admin(self, telegram_id: int):
        user = self.get_by_telegram_id(telegram_id)
        if user and user.role == Role.ADMIN:
            conn = get_connection()
            conn.execute("DELETE FROM users WHERE telegram_id = ?", (telegram_id,))
            conn.commit()
            conn.close()

    def remove_student(self, telegram_id: int):
        user = self.get_by_telegram_id(telegram_id)
        if user and user.role == Role.STUDENT:
            conn = get_connection()
            conn.execute("DELETE FROM users WHERE telegram_id = ?", (telegram_id,))
            conn.commit()
            conn.close()