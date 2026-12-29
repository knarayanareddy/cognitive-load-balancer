import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from backend.auth import auth
from backend.auth.privacy import anonymize_data, check_consent


def cred(value: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=value)


def test_dev_mode_allows_without_token(monkeypatch):
    monkeypatch.delenv("CLB_API_TOKEN", raising=False)
    assert auth.verify_token(None) == {"user_id": "local"}


def test_configured_token_requires_matching_bearer(monkeypatch):
    monkeypatch.setenv("CLB_API_TOKEN", "s3cret")
    assert auth.verify_token(cred("s3cret")) == {"user_id": "api-token"}
    with pytest.raises(HTTPException) as exc:
        auth.verify_token(cred("wrong"))
    assert exc.value.status_code == 401
    with pytest.raises(HTTPException):
        auth.verify_token(None)


def test_production_requires_configured_token(monkeypatch):
    monkeypatch.setenv("CLB_ENV", "production")
    monkeypatch.delenv("CLB_API_TOKEN", raising=False)
    with pytest.raises(RuntimeError):
        auth.require_production_token()
    monkeypatch.setenv("CLB_API_TOKEN", "token")
    auth.require_production_token()


def test_ws_token_matches_when_configured(monkeypatch):
    monkeypatch.delenv("CLB_API_TOKEN", raising=False)
    assert auth.verify_ws_token(None) is True
    monkeypatch.setenv("CLB_API_TOKEN", "abc")
    assert auth.verify_ws_token("abc") is True
    assert auth.verify_ws_token("nope") is False
    assert auth.verify_ws_token(None) is False


def test_anonymize_returns_copy_and_redacts_identifiers():
    original = {
        "email": "alice@example.com",
        "display_name": "Alice",
        "score": 72,
        "nested": {"keep": True},
    }
    result = anonymize_data(original)
    assert result["email"] == "[redacted]"
    assert result["display_name"] == "[redacted]"
    assert result["score"] == 72
    assert result["nested"] == {"keep": True}
    assert original["email"] == "alice@example.com"


def test_consent_levels():
    assert check_consent("FULL") is True
    assert check_consent("STANDARD") is True
    assert check_consent("BASIC") is False
    assert check_consent(None) is False
