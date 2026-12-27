from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class AnswerChoice(Enum):
    YES = "yes"
    NO = "no"
    ABSTAIN = "abstain"


@dataclass
class PollAnswer:
    id: str
    poll_id: str
    user_id: int
    answer: AnswerChoice
    answered_at: datetime = field(default_factory=datetime.utcnow)
