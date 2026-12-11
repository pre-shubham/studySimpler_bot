
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from pymongo import ReturnDocument

from app.database import users_collection

from app.utils.constants import PLANS, TIMEZONE

from app.services.subscription_service import (
    get_effective_plan
)


def get_today():

    return datetime.now(
        ZoneInfo(TIMEZONE)
    ).date().isoformat()


async def reserve_question(telegram_id):

    # Current date according to MongoDB server time
    today = {
        "$dateToString": {
            "format": "%Y-%m-%d",
            "date": "$$NOW",
            "timezone": TIMEZONE
        }
    }

    # Calculate valid subscription limit
    daily_limit = {
        "$switch": {
            "branches": [
                {
                    "case": {
                        "$and": [
                            {"$eq": ["$plan", "premium"]},
                            {
                                "$gt": [
                                    "$subscription_expiry",
                                    "$$NOW"
                                ]
                            }
                        ]
                    },
                    "then": PLANS["premium"]["daily_limit"]
                },
                {
                    "case": {
                        "$and": [
                            {"$eq": ["$plan", "pro"]},
                            {
                                "$gt": [
                                    "$subscription_expiry",
                                    "$$NOW"
                                ]
                            }
                        ]
                    },
                    "then": PLANS["pro"]["daily_limit"]
                }
            ],

            "default": PLANS["free"]["daily_limit"]
        }
    }

    # If the date has changed, treat usage as zero
    current_usage = {
        "$cond": [
            {"$eq": ["$usage_date", today]},
            {"$ifNull": ["$daily_questions", 0]},
            0
        ]
    }

    user = await users_collection.find_one_and_update(

        {
            "telegram_id": telegram_id,

            "is_active": True,

            "$expr": {
                "$lt": [
                    current_usage,
                    daily_limit
                ]
            }
        },

        [
            {
                "$set": {
                    "daily_questions": {
                        "$add": [current_usage, 1]
                    },

                    "usage_date": today,

                    "last_active": "$$NOW"
                }
            }
        ],

        return_document=ReturnDocument.AFTER
    )

    return user


async def refund_question(
    telegram_id,
    reservation_date
):

    await users_collection.update_one(

        {
            "telegram_id": telegram_id,

            "usage_date": reservation_date,

            "daily_questions": {"$gt": 0}
        },

        {
            "$inc": {
                "daily_questions": -1
            }
        }
    )


async def complete_question(telegram_id):

    await users_collection.update_one(

        {"telegram_id": telegram_id},

        {
            "$inc": {
                "total_questions": 1
            },

            "$set": {
                "last_active": datetime.now(timezone.utc)
            }
        }
    )


def get_usage_summary(user):

    plan = get_effective_plan(user)

    limit = PLANS[plan]["daily_limit"]

    used = (
        user.get("daily_questions", 0)
        if user.get("usage_date") == get_today()
        else 0
    )

    remaining = max(0, limit - used)

    return {
        "plan": plan,
        "daily_limit": limit,
        "used": used,
        "remaining": remaining,
        "total_questions": user.get(
            "total_questions", 0
        )
    }
