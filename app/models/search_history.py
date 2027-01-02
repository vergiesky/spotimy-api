from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.dialects.postgresql import UUID

from app.extensions import db

class SearchHistory(db.Model):
    __tablename__ = "search_history"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    query_text = db.Column(db.String(255), nullable=False)
    searched_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Kata yang sama hanya disimpan sekali per user, tanpa membedakan huruf besar dan kecil
    __table_args__ = (
        db.Index("uq_search_history_user_query", "user_id", db.func.lower(query_text), unique=True),
    )

    def to_dict(self):
        return {
            "id": str(self.id),
            "query": self.query_text,
        }

    def __repr__(self):
        return f"<SearchHistory {self.query_text}>"
