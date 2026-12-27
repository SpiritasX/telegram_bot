from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class DiscussionStatus(Enum):
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    CLOSED = "closed"


@dataclass
class Discussion:
    id: str
    title: str
    moderator_id: int
    status: DiscussionStatus = DiscussionStatus.SCHEDULED
    scheduled_time: datetime | None = None
    created_at: datetime = field(default_factory=datetime.utcnow)
