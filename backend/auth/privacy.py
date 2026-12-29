from copy import deepcopy

SENSITIVE_KEYS = {
    "email",
    "display_name",
    "name",
    "slack_user_id",
    "token",
    "api_token",
    "authorization",
}


def anonymize_data(data: dict) -> dict:
    """Return a copy with common personal identifiers redacted."""
    redacted = deepcopy(data)
    for key in list(redacted.keys()):
        if key.lower() in SENSITIVE_KEYS and redacted[key] is not None:
            redacted[key] = "[redacted]"
    return redacted


def check_consent(consent_level: str | None) -> bool:
    """Allow interventions only for members with standard or full consent."""
    return (consent_level or "").upper() in {"STANDARD", "FULL"}
