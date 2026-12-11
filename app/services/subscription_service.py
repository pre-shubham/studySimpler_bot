
from datetime import datetime, timezone, timedelta

from app.database import users_collection

from app.models.subscription import SubscriptionPlan

from app.utils.constants import PLANS, FREE_PLAN


def get_effective_plan(user):

    plan = user.get("plan", FREE_PLAN)

    if plan not in PLANS:
        return FREE_PLAN

    if plan == FREE_PLAN:
        return FREE_PLAN

    expiry = user.get("subscription_expiry")

    if expiry is None:
        return FREE_PLAN

    # PyMongo may return naive UTC datetimes
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    now = datetime.now(timezone.utc)

    if expiry <= now:
        return FREE_PLAN

    return plan


def get_daily_limit(user):

    plan = get_effective_plan(user)

    return PLANS[plan]["daily_limit"]


async def activate_subscription(
    telegram_id: int,
    plan: str,
    days: int = 30
):

    plan = SubscriptionPlan(plan).value

    if plan != FREE_PLAN and days <= 0:
        raise ValueError("Days must be positive")

    now = datetime.now(timezone.utc)

    expiry = (
        None
        if plan == FREE_PLAN
        else now + timedelta(days=days)
    )

    result = await users_collection.update_one(
        {"telegram_id": telegram_id},
        {
            "$set": {
                "plan": plan,
                "subscription_expiry": expiry
            }
        }
    )

    return result.matched_count == 1
