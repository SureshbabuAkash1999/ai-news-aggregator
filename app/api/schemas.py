from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DigestOut(BaseModel):
    id: str
    article_type: str
    url: str
    title: str
    summary: str
    relevance_score: Optional[float] = None
    rank: Optional[int] = None
    reasoning: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True  # lets FastAPI build this from ORM objects


class ArticleOut(BaseModel):
    id: str
    title: str
    url: str
    source: str
    description: Optional[str] = None
    published_at: datetime
    has_digest: bool = False


class ChatRequest(BaseModel):
    message: str
    digest_id: Optional[str] = None      # set when chatting about one tile
    history: List[dict] = []             # [{"role": "user"|"assistant", "content": ...}]


class ChatResponse(BaseModel):
    answer: str
    sources: List[dict]                  # [{"title": ..., "url": ...}]