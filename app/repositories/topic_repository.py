from app.database.connection import get_connection
import uuid
from datetime import datetime

class TopicRepository:
    def get_all(self) -> dict:
        conn = get_connection()
        topics_rows = conn.execute("SELECT * FROM topics").fetchall()
        result = {}
        for row in topics_rows:
            topic_id = row["id"]
            title = row["title"]
            author_id = row["author_id"]
            description = row["description"]
            created_at = row["created_at"]
            last_updated_at = row["last_updated_at"]
            
            votes_rows = conn.execute("SELECT user_id FROM topic_votes WHERE topic_id = ?", (topic_id,)).fetchall()
            voters = []
            for v in votes_rows:
                try:
                    voters.append(int(v["user_id"]))
                except ValueError:
                    voters.append(v["user_id"])
            
            try:
                author_id_int = int(author_id)
            except ValueError:
                author_id_int = author_id

            result[title] = {
                "id": topic_id,
                "author": author_id_int,
                "description": description,
                "created_at": created_at,
                "last_updated_at": last_updated_at,
                "voters": voters
            }
        conn.close()
        return result

    def get_details(self, title: str) -> dict | None:
        conn = get_connection()
        row = conn.execute("SELECT * FROM topics WHERE title = ?", (title,)).fetchone()
        if not row:
            conn.close()
            return None
        
        topic_id = row["id"]
        sources_rows = conn.execute("SELECT * FROM topic_sources WHERE topic_id = ?", (topic_id,)).fetchall()
        sources = []
        for s in sources_rows:
            sources.append({
                "id": s["id"],
                "type": s["type"],
                "content": s["content"],
                "name": s["name"]
            })
            
        votes_rows = conn.execute("SELECT user_id FROM topic_votes WHERE topic_id = ?", (topic_id,)).fetchall()
        voters = []
        for v in votes_rows:
            try:
                voters.append(int(v["user_id"]))
            except ValueError:
                voters.append(v["user_id"])
        
        result = {
            "id": topic_id,
            "title": row["title"],
            "description": row["description"],
            "author_id": row["author_id"],
            "created_at": row["created_at"],
            "last_updated_at": row["last_updated_at"],
            "sources": sources,
            "voters": voters
        }
        conn.close()
        return result

    # TODO checks only for identical titles without normalization or anything?
    def exists(self, title: str) -> bool:
        conn = get_connection()
        row = conn.execute("SELECT 1 FROM topics WHERE title = ?", (title,)).fetchone()
        conn.close()
        return row is not None

    def add(self, title: str, author_id: int, description: str = None) -> str:
        conn = get_connection()
        topic_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()
        conn.execute("INSERT INTO topics (id, title, author_id, description, created_at, last_updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                     (topic_id, title, str(author_id), description, now, now))
        conn.commit()
        conn.close()
        return topic_id

    def add_source(self, topic_id: str, source_type: str, content: str, name: str = None):
        conn = get_connection()
        conn.execute("INSERT INTO topic_sources (id, topic_id, type, content, name) VALUES (?, ?, ?, ?, ?)",
                     (str(uuid.uuid4()), topic_id, source_type, content, name))
        conn.commit()
        conn.close()

    def get_source(self, source_id: str) -> dict | None:
        conn = get_connection()
        row = conn.execute("SELECT * FROM topic_sources WHERE id = ?", (source_id,)).fetchone()
        conn.close()
        if row:
            return {
                "id": row["id"],
                "topic_id": row["topic_id"],
                "type": row["type"],
                "content": row["content"],
                "name": row["name"]
            }
        return None

    def toggle_vote(self, title: str, user_id: int) -> bool:
        conn = get_connection()
        topic = conn.execute("SELECT id FROM topics WHERE title = ?", (title,)).fetchone()
        if not topic:
            conn.close()
            return False
        
        topic_id = topic["id"]
        vote = conn.execute("SELECT 1 FROM topic_votes WHERE topic_id = ? AND user_id = ?", 
                            (topic_id, str(user_id))).fetchone()
        
        if vote:
            conn.execute("DELETE FROM topic_votes WHERE topic_id = ? AND user_id = ?", 
                         (topic_id, str(user_id)))
            added = False
        else:
            conn.execute("INSERT INTO topic_votes (topic_id, user_id) VALUES (?, ?)", 
                         (topic_id, str(user_id)))
            added = True
        
        conn.commit()
        conn.close()
        return added

    def count_by_author(self, author_id: int) -> int:
        conn = get_connection()
        row = conn.execute("SELECT COUNT(*) as count FROM topics WHERE author_id = ?", (str(author_id),)).fetchone()
        conn.close()
        return row["count"]

    def clear(self):
        conn = get_connection()
        conn.execute("DELETE FROM topic_votes")
        conn.execute("DELETE FROM topics")
        conn.commit()
        conn.close()
