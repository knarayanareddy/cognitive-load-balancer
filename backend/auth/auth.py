import hmac
import os
from typing import Optional

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

security = HTTPBearer(auto_error=False)


def configured_token() -> Optional[str]:
    token = os.getenv("CLB_API_TOKEN", "").strip()
    return token or None


def tokens_match(candidate: Optional[str], expected: Optional[str]) -> bool:
    if not expected or candidate is None:
        return False
    return hmac.compare_digest(candidate.encode("utf-8"), expected.encode("utf-8"))


def require_production_token() -> None:
    """Fail closed in production when no API token is configured."""
    if os.getenv("CLB_ENV", "development").lower() == "production" and not configured_token():
        raise RuntimeError("CLB_API_TOKEN must be set when CLB_ENV=production")


def verify_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
):
    expected = configured_token()
    if not expected:
        # Local/demo mode. Production startup rejects this via require_production_token().
        return {"user_id": "local"}

    candidate = credentials.credentials if credentials else None
    if not tokens_match(candidate, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing API token")
    return {"user_id": "api-token"}


def verify_ws_token(token: Optional[str]) -> bool:
    expected = configured_token()
    if not expected:
        return True
    return tokens_match(token, expected)
