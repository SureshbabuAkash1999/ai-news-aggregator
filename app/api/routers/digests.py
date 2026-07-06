from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.api.schemas import DigestOut
from app.database.repository import Repository

router = APIRouter(prefix="/digests", tags=["digests"])


@router.get("", response_model=List[DigestOut])
def list_digests(limit: int = 50, offset: int = 0,
                 db: Session = Depends(get_db)):
    return Repository(db).get_digests(limit=limit, offset=offset)