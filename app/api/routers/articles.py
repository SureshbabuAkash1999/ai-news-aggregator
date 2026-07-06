from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.api.schemas import ArticleOut
from app.database.repository import Repository

router = APIRouter(prefix="/articles", tags=["articles"])


@router.get("", response_model=List[ArticleOut])
def list_articles(source: str, limit: int = 50, offset: int = 0,
                  db: Session = Depends(get_db)):
    if source not in ("youtube", "openai", "anthropic"):
        raise HTTPException(400, "source must be youtube|openai|anthropic")
    return Repository(db).get_articles_by_source(source, limit, offset)