from typing import List, Optional

from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.database.models import (AnthropicArticle, Digest, DigestEmbedding,
                                 OpenAIArticle, User, YouTubeVideo)


class Repository:
    """All DB access goes through here — no other layer touches the session."""

    def __init__(self, session: Optional[Session] = None):
        self.session = session or SessionLocal()

    def _bulk_insert_new(self, model, rows: List[dict], pk_field: str) -> int:
        """Insert rows whose primary key isn't already present. Returns count."""
        if not rows:
            return 0
        pk_col = getattr(model, pk_field)
        incoming_pks = [r[pk_field] for r in rows]
        existing = {
            pk for (pk,) in
            self.session.query(pk_col).filter(pk_col.in_(incoming_pks)).all()
        }
        new_objs = [model(**r) for r in rows if r[pk_field] not in existing]
        if new_objs:
            self.session.add_all(new_objs)
            self.session.commit()
        return len(new_objs)

    # -- scraper writes ----------------------------------------------------
    def bulk_create_youtube_videos(self, rows: List[dict]) -> int:
        return self._bulk_insert_new(YouTubeVideo, rows, "video_id")

    def bulk_create_openai_articles(self, rows: List[dict]) -> int:
        return self._bulk_insert_new(OpenAIArticle, rows, "guid")

    def bulk_create_anthropic_articles(self, rows: List[dict]) -> int:
        return self._bulk_insert_new(AnthropicArticle, rows, "guid")

    def close(self):
        self.session.close()

# -- digest pipeline ---------------------------------------------------
    def get_undigested(self) -> List[dict]:
        """All articles across the 3 tables that have no digest row yet."""
        digested = {d.id for d in self.session.query(Digest.id).all()}
        items = []
        for video in self.session.query(YouTubeVideo).all():
            if f"youtube:{video.video_id}" not in digested:
                items.append({
                    "article_type": "youtube", "article_id": video.video_id,
                    "url": video.url, "title": video.title,
                    "published_at": video.published_at,
                    "content": video.transcript or video.description or "",
                })
        for art in self.session.query(OpenAIArticle).all():
            if f"openai:{art.guid}" not in digested:
                items.append({
                    "article_type": "openai", "article_id": art.guid,
                    "url": art.url, "title": art.title,
                    "published_at": art.published_at,
                    "content": art.description or "",
                })
        for art in self.session.query(AnthropicArticle).all():
            if f"anthropic:{art.guid}" not in digested:
                items.append({
                    "article_type": "anthropic", "article_id": art.guid,
                    "url": art.url, "title": art.title,
                    "published_at": art.published_at,
                    "content": art.markdown or art.description or "",
                })
        return items

    def create_digest(self, article_type: str, article_id: str, url: str,
                      title: str, summary: str) -> Digest:
        digest = Digest(
            id=f"{article_type}:{article_id}", article_type=article_type,
            article_id=article_id, url=url, title=title, summary=summary,
        )
        self.session.add(digest)
        self.session.commit()
        return digest

    def get_digests_without_embedding(self) -> List[Digest]:
        embedded = {e.digest_id for e in self.session.query(DigestEmbedding.digest_id).all()}
        return [d for d in self.session.query(Digest).all() if d.id not in embedded]

    def create_embedding(self, digest_id: str, embedding, content: str,
                         source: str, published_at) -> None:
        self.session.add(DigestEmbedding(
            digest_id=digest_id, embedding=embedding, content=content,
            source=source, published_at=published_at,
        ))
        self.session.commit()

    def get_all_digests(self) -> List[Digest]:
        return self.session.query(Digest).order_by(Digest.created_at.desc()).all()

    def update_ranking(self, digest_id: str, score: float, rank: int,
                       reasoning: str) -> None:
        d = self.session.get(Digest, digest_id)
        if d:
            d.relevance_score, d.rank, d.reasoning = score, rank, reasoning
            self.session.commit()
# -- API queries ---------------------------------------------------------
    def get_digests(self, limit: int = 50, offset: int = 0) -> List[Digest]:
        return (self.session.query(Digest)
                .order_by(Digest.rank.asc().nulls_last())
                .limit(limit).offset(offset).all())

    def get_digest(self, digest_id: str) -> Optional[Digest]:
        return self.session.get(Digest, digest_id)

    def get_articles_by_source(self, source: str, limit: int = 50,
                               offset: int = 0) -> List[dict]:
        model_map = {
            "youtube": (YouTubeVideo, YouTubeVideo.video_id),
            "openai": (OpenAIArticle, OpenAIArticle.guid),
            "anthropic": (AnthropicArticle, AnthropicArticle.guid),
        }
        model, pk = model_map[source]
        digested = {d.id for d in self.session.query(Digest.id).all()}
        rows = (self.session.query(model)
                .order_by(model.published_at.desc())
                .limit(limit).offset(offset).all())
        return [{
            "id": getattr(r, pk.key), "title": r.title, "url": r.url,
            "source": source, "description": r.description,
            "published_at": r.published_at,
            "has_digest": f"{source}:{getattr(r, pk.key)}" in digested,
        } for r in rows]

    def similarity_search(self, query_vector, k: int = 6,
                          exclude_id: Optional[str] = None) -> List[DigestEmbedding]:
        q = self.session.query(DigestEmbedding)
        if exclude_id:
            q = q.filter(DigestEmbedding.digest_id != exclude_id)
        return (q.order_by(DigestEmbedding.embedding.cosine_distance(query_vector))
                .limit(k).all())

    # -- users ----------------------------------------------------------------
    def get_user_by_email(self, email: str) -> Optional[User]:
        return self.session.query(User).filter_by(email=email).first()

    def create_user(self, email: str, password_hash: str) -> User:
        user = User(email=email, password_hash=password_hash)
        self.session.add(user)
        self.session.commit()
        return user            