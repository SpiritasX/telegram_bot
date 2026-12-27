from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class PollStatus(Enum):
    PENDING = "pending"
    ACTIVE = "active"
    CLOSED = "closed"


@dataclass
class Poll:
    id: str
    discussion_id: str
    question: str
    status: PollStatus = PollStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
