from app.repositories.topic_repository import TopicRepository
from app.config.messages import LIMIT_REACHED, TOPIC_EXISTS, TOPIC_ADDED, VOTE_ADDED, VOTE_REMOVED

MAX_TOPICS_PER_USER = 2


class TopicService:
    def __init__(self, repo: TopicRepository):
        self.repo = repo

    def get_all(self) -> dict:
        return self.repo.get_all()

    def add_topic(self, user_id: int, title: str) -> str:
        return self.add_topic_full(user_id, title)

    def add_topic_full(self, user_id: int, title: str, description: str = None, sources: list[dict] = None) -> str:
        if self.repo.count_by_author(user_id) >= MAX_TOPICS_PER_USER:
            return LIMIT_REACHED
        if self.repo.exists(title):
            return TOPIC_EXISTS
        
        topic_id = self.repo.add(title, user_id, description)
        if sources:
            for s in sources:
                self.repo.add_source(topic_id, s['type'], s['content'], s.get('name'))
        
        return TOPIC_ADDED.format(title=title)

    def toggle_vote(self, user_id: int, title: str) -> str | None:
        if not self.repo.exists(title):
            return None
        added = self.repo.toggle_vote(title, user_id)
        return VOTE_ADDED.format(title=title) if added else VOTE_REMOVED.format(title=title)

    def get_leaderboard(self) -> list[dict]:
        topics = self.repo.get_all()
        sorted_topics = sorted(
            [{"title": title, "votes": len(data["voters"]), "voters": data["voters"]} for title, data in topics.items()],
            key=lambda x: x["votes"],
            reverse=True,
        )
        return sorted_topics

    def get_topic_details(self, title: str) -> dict | None:
        return self.repo.get_details(title)

    def get_source(self, source_id: str) -> dict | None:
        return self.repo.get_source(source_id)

    def clear(self):
        self.repo.clear()
