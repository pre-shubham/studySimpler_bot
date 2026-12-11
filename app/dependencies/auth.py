
import secrets

from fastapi import (
    Depends,
    HTTPException,
    status
)

from fastapi.security import APIKeyHeader

from app.config import (
    INTERNAL_API_KEY,
    ADMIN_API_KEY
)


internal_key_header = APIKeyHeader(
    name="X-API-Key",
    scheme_name="InternalAPIKey",
    auto_error=False
)


admin_key_header = APIKeyHeader(
    name="X-Admin-Key",
    scheme_name="AdminAPIKey",
    auto_error=False
)


async def require_internal_key(
    api_key: str | None = Depends(
        internal_key_header
    )
):

    if (
        not api_key
        or not INTERNAL_API_KEY
        or not secrets.compare_digest(
            api_key.encode(),
            INTERNAL_API_KEY.encode()
        )
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )


async def require_admin_key(
    api_key: str | None = Depends(
        admin_key_header
    )
):

    if (
        not api_key
        or not ADMIN_API_KEY
        or not secrets.compare_digest(
            api_key.encode(),
            ADMIN_API_KEY.encode()
        )
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing admin key"
        )
