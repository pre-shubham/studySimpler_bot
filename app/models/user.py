
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def create_user_document(
    telegram_id,
    first_name,
    username
):

    now = datetime.now(timezone.utc)

    return {
        "telegram_id": telegram_id,
        "first_name": first_name,
        "username": username,

        "plan": "free",

        "total_questions": 0,
        "daily_questions": 0,

        "usage_date": now.astimezone(
            ZoneInfo("Asia/Kolkata")
        ).date().isoformat(),

        "is_active": True,

        "created_at": now,
        "last_active": now,

        "subscription_expiry": None
    }
