import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.api.security import decode_token
from app.database.connection import SessionLocal

bearer = HTTPBearer()


def get_db():
    db = SessionLocal()
    try:
        yield db          # request handler runs here
    finally:
        db.close()        # always closed, even on errors


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
) -> str:
    try:
        return decode_token(creds.credentials)
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")