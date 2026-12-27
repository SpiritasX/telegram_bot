from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Topic:
    id: str
    title: str
    author_id: int
    voters: list[int] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
