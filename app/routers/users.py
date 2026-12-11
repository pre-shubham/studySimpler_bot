
from datetime import timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path
)

from app.dependencies.auth import (
    require_internal_key
)

from app.schemas.user import UserResponse

from app.services.user_service import get_user

from app.services.usage_service import (
    get_usage_summary
)


router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[
        Depends(require_internal_key)
    ]
)


@router.get(
    "/{telegram_id}",
    response_model=UserResponse
)
async def get_user_profile(
    telegram_id: int = Path(
        gt=0,
        le=9223372036854775807
    )
):

    user = await get_user(telegram_id)

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    stats = get_usage_summary(user)

    expiry = user.get("subscription_expiry")

    if expiry and expiry.tzinfo is None:
        expiry = expiry.replace(
            tzinfo=timezone.utc
        )

    created_at = user["created_at"]

    if created_at.tzinfo is None:
        created_at = created_at.replace(
            tzinfo=timezone.utc
        )

    return UserResponse(

        telegram_id=user["telegram_id"],

        first_name=user["first_name"],

        username=user.get("username"),

        plan=stats["plan"],

        is_active=user["is_active"],

        total_questions=stats["total_questions"],

        daily_questions=stats["used"],

        daily_limit=stats["daily_limit"],

        remaining_questions=stats["remaining"],

        subscription_expiry=expiry,

        created_at=created_at
    )


@router.get("/{telegram_id}/usage")
async def get_user_usage(
    telegram_id: int = Path(
        gt=0,
        le=9223372036854775807
    )
):

    user = await get_user(telegram_id)

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return get_usage_summary(user)
