from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api import security
from app.api.deps import get_current_user, get_db
from app.api.schemas import LoginRequest, TokenResponse
from app.database.repository import Repository

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = Repository(db).get_user_by_email(body.email)
    if not user or not security.verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return TokenResponse(access_token=security.create_access_token(user.email))


@router.get("/me")
def me(email: str = Depends(get_current_user)):
    return {"email": email}