import os
import secrets

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader


API_KEY_ENV = "NETWORK_MONITOR_API_KEY"
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(api_key: str | None = Security(api_key_header)) -> None:
    expected_key = os.getenv(API_KEY_ENV)

    if not expected_key:
        return

    if api_key and secrets.compare_digest(api_key, expected_key):
        return

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="API key invalida o ausente.",
    )
