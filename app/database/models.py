from datetime import datetime, timezone

from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import declarative_base

from app.config import settings

Base = declarative_base()


def utcnow():
    return datetime.now(timezone.utc)


class YouTubeVideo(Base):
    __tablename__ = "youtube_videos"

    video_id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    channel_id = Column(String, nullable=False)
    published_at = Column(DateTime, nullable=False)
    description = Column(Text)
    transcript = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class OpenAIArticle(Base):
    __tablename__ = "openai_articles"

    guid = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    description = Column(Text)
    published_at = Column(DateTime, nullable=False)
    category = Column(String, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class AnthropicArticle(Base):
    __tablename__ = "anthropic_articles"

    guid = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    description = Column(Text)
    published_at = Column(DateTime, nullable=False)
    category = Column(String, nullable=True)
    markdown = Column(Text, nullable=True)  # full article as markdown
    created_at = Column(DateTime, default=utcnow)


class Digest(Base):
    __tablename__ = "digests"

    id = Column(String, primary_key=True)  # "{article_type}:{article_id}"
    article_type = Column(String, nullable=False)  # youtube | openai | anthropic
    article_id = Column(String, nullable=False)
    url = Column(String, nullable=False)
    title = Column(String, nullable=False)  # attractive heading from the agent
    summary = Column(Text, nullable=False)
    relevance_score = Column(Float, nullable=True)  # curator agent
    rank = Column(Integer, nullable=True)
    reasoning = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class DigestEmbedding(Base):
    __tablename__ = "digest_embeddings"

    digest_id = Column(String, primary_key=True)  # FK to digests.id
    embedding = Column(Vector(settings.EMBEDDING_DIM), nullable=False)
    content = Column(Text, nullable=False)  # the exact text that was embedded
    source = Column(String, nullable=False)
    published_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=utcnow)