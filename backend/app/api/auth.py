from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_tokens, decode_token
from app.db.base import get_db
from app.models.user import User
from app.schemas.auth import WxLoginRequest, TokenResponse, RefreshTokenRequest, UserInfo
from app.services.wx_auth import code2session, WxAuthError
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/wx-login", response_model=TokenResponse)
async def wx_login(request: WxLoginRequest, db: Session = Depends(get_db)):
    """
    WeChat Mini Program login endpoint.
    Receives a login code from wx.login, exchanges it for openid,
    creates user if not exists, and returns JWT tokens.
    """
    try:
        session_info = await code2session(request.code)
    except WxAuthError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    openid = session_info["openid"]
    user = db.query(User).filter(User.openid == openid).first()

    now = datetime.now(timezone.utc)
    if not user:
        user = User(
            openid=openid,
            unionid=session_info.get("unionid"),
            last_login_at=now,
        )
        db.add(user)
    else:
        user.last_login_at = now

    db.commit()

    access_token, refresh_token = create_tokens(openid)
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """
    Refresh access token using a valid refresh token.
    """
    payload = decode_token(request.refresh_token)
    if not payload or payload.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.openid == payload.sub).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token, refresh_token = create_tokens(payload.sub)
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserInfo)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user info.
    """
    return current_user
