from dataclasses import dataclass, field
from datetime import datetime
from app.model.Role import Role

@dataclass
class User:
    id: str
    telegram_id: int
    role: Role
    username: str = ""
    first_name: str = ""
    last_name: str = ""
    added_at: datetime = field(default_factory=datetime.utcnow)
    student_id: str = None
    added_by: int = None
