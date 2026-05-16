from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

from jose import jwt, JWTError
from pydantic import BaseModel

from app.core.config import settings


class TokenPayload(BaseModel):
    sub: str  # user openid
    type: str  # "access" or "refresh"
    exp: Optional[datetime] = None


def create_tokens(openid: str) -> Tuple[str, str]:
    """Create access and refresh tokens for a user."""
    access_token = _create_token(
        openid=openid,
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = _create_token(
        openid=openid,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    return access_token, refresh_token


def _create_token(
    openid: str, token_type: str, expires_delta: timedelta
) -> str:
    now = datetime.now(timezone.utc)
    expire = now + expires_delta
    payload = {
        "sub": openid,
        "type": token_type,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Optional[TokenPayload]:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return TokenPayload(
            sub=payload.get("sub"),
            type=payload.get("type"),
            exp=datetime.fromtimestamp(payload.get("exp"), tz=timezone.utc)
            if payload.get("exp")
            else None,
        )
    except JWTError:
        return None
