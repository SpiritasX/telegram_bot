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
                added_at=datetime.fromisoformat(row["added_at"]),
                student_id=row["student_id"],
                added_by=row["added_by"]
            )
        return None

    def save(self, user: User):
        conn = get_connection()
        conn.execute("""
            INSERT OR REPLACE INTO users (id, telegram_id, role, username, first_name, last_name, added_at, student_id, added_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user.id, user.telegram_id, user.role.value, user.username,
            user.first_name, user.last_name, user.added_at.isoformat(),
            user.student_id, user.added_by
        ))
        conn.commit()
        conn.close()

    def is_admin(self, telegram_id: int) -> bool:
        user = self.get_by_telegram_id(telegram_id)
        return user is not None and user.role in [Role.ADMIN, Role.SUPERADMIN]

    def is_student(self, telegram_id: int) -> bool:
        user = self.get_by_telegram_id(telegram_id)
        return user is not None

    def add_admin(self, added_by: int, telegram_id: int):
        user = self.get_by_telegram_id(telegram_id)
        if user:
            # TODO doesn't mark who changed their role
            user.role = Role.ADMIN
            self.save(user)
        else:
            new_user = User(id=str(uuid.uuid4()), telegram_id=telegram_id, role=Role.ADMIN, added_by=added_by)
            self.save(new_user)

    def add_student(self, telegram_id: int, student_id: str = None, added_by: int = None):
        user = self.get_by_telegram_id(telegram_id)
        if not user:
            new_user = User(
                id=str(uuid.uuid4()),
                telegram_id=telegram_id,
                role=Role.STUDENT,
                student_id=student_id,
                added_by=added_by
            )
            self.save(new_user)
        else:
            if user.role not in [Role.ADMIN, Role.SUPERADMIN]:
                user.role = Role.STUDENT
            user.student_id = student_id
            user.added_by = added_by
            self.save(user)

    def remove(self, telegram_id: int):
        user = self.get_by_telegram_id(telegram_id)
        if user:
            conn = get_connection()
            conn.execute("DELETE FROM users WHERE telegram_id = ?", (telegram_id,))
            conn.commit()
            conn.close()

    def get_by_student_id(self, student_id: str) -> User | None:
        conn = get_connection()
        row = conn.execute("SELECT * FROM users WHERE student_id = ?", (student_id,)).fetchone()
        conn.close()
        if row:
            return User(
                id=row["id"],
                telegram_id=row["telegram_id"],
                role=Role(row["role"]),
                username=row["username"] or "",
                first_name=row["first_name"] or "",
                last_name=row["last_name"] or "",
                added_at=datetime.fromisoformat(row["added_at"]),
                student_id=row["student_id"],
                added_by=row["added_by"]
            )
        return None

    def save_registration_code(self, code: str, telegram_id: int, expires_at: datetime):
        conn = get_connection()
        conn.execute("INSERT INTO registration_codes (code, telegram_id, expires_at) VALUES (?, ?, ?)",
                     (code, telegram_id, expires_at.isoformat()))
        conn.commit()
        conn.close()

    def get_registration_code(self, code: str) -> dict | None:
        conn = get_connection()
        row = conn.execute("SELECT * FROM registration_codes WHERE code = ?", (code,)).fetchone()
        conn.close()
        if row:
            return {
                "code": row["code"],
                "telegram_id": row["telegram_id"],
                "expires_at": datetime.fromisoformat(row["expires_at"])
            }
        return None

    def delete_registration_code(self, code: str):
        conn = get_connection()
        conn.execute("DELETE FROM registration_codes WHERE code = ?", (code,))
        conn.commit()
        conn.close()

    def delete_expired_registration_codes(self):
        conn = get_connection()
        now = datetime.utcnow().isoformat()
        conn.execute("DELETE FROM registration_codes WHERE expires_at < ?", (now,))
        conn.commit()
        conn.close()