
from datetime import datetime

from typing import Literal

from pydantic import BaseModel


class UserResponse(BaseModel):

    telegram_id: int

    first_name: str

    username: str | None = None

    plan: Literal[
        "free",
        "premium",
        "pro"
    ]

    is_active: bool

    total_questions: int

    daily_questions: int

    daily_limit: int

    remaining_questions: int

    subscription_expiry: datetime | None = None

    created_at: datetime
