
import asyncio

from datetime import (
    datetime,
    timezone,
    timedelta
)

from fastapi import (
    APIRouter,
    Depends
)

from app.dependencies.auth import (
    require_admin_key
)

from app.database import (
    users_collection,
    notes_collection,
    quizzes_collection,
    interviews_collection
)


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[
        Depends(require_admin_key)
    ]
)


@router.get("/stats")
async def admin_stats():

    now = datetime.now(timezone.utc)

    yesterday = now - timedelta(hours=24)

    (

        total_users,

        active_users_24h,

        premium_users,

        pro_users,

        total_notes,

        completed_quizzes,

        completed_interviews

    ) = await asyncio.gather(

        users_collection.count_documents({}),

        users_collection.count_documents({
            "is_active": True,
            "last_active": {
                "$gte": yesterday
            }
        }),

        users_collection.count_documents({
            "plan": "premium",
            "subscription_expiry": {
                "$gt": now
            },
            "is_active": True
        }),

        users_collection.count_documents({
            "plan": "pro",
            "subscription_expiry": {
                "$gt": now
            },
            "is_active": True
        }),

        notes_collection.count_documents({}),

        quizzes_collection.count_documents({
            "status": "completed"
        }),

        interviews_collection.count_documents({
            "status": "completed"
        })
    )

    cursor = await users_collection.aggregate([

        {
            "$group": {

                "_id": None,

                "total_questions": {
                    "$sum": "$total_questions"
                }
            }
        }
    ])

    totals = await cursor.to_list(length=1)

    total_questions = (

        totals[0]["total_questions"]

        if totals

        else 0
    )

    return {

        "users": {

            "total": total_users,

            "active_last_24h": active_users_24h,

            "premium": premium_users,

            "pro": pro_users
        },

        "learning": {

            "total_questions": total_questions,

            "cached_notes": total_notes,

            "completed_quizzes": completed_quizzes,

            "completed_interviews": completed_interviews
        },

        "generated_at": now
    }
