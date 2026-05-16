import hashlib
from typing import Optional
import httpx

from app.core.config import settings


class WxAuthError(Exception):
    pass


async def code2session(code: str) -> dict:
    """
    Exchange WeChat login code for openid and session_key.
    In mock mode, derives a deterministic openid from the code.
    """
    if settings.WX_MOCK_MODE:
        # Mock mode: deterministic openid from code for reproducible testing
        openid = f"mock_openid_{hashlib.sha256(code.encode()).hexdigest()[:16]}"
        return {
            "openid": openid,
            "session_key": "mock_session_key",
        }

    if not settings.WX_APPID or not settings.WX_SECRET:
        raise WxAuthError("WeChat app credentials not configured")

    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WX_APPID,
        "secret": settings.WX_SECRET,
        "js_code": code,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params, timeout=10.0)
        data = resp.json()

    if "errcode" in data:
        raise WxAuthError(f"WeChat API error: {data.get('errmsg', 'unknown')}")

    if "openid" not in data:
        raise WxAuthError("Invalid response from WeChat API")

    return {
        "openid": data["openid"],
        "session_key": data.get("session_key"),
        "unionid": data.get("unionid"),
    }
