
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path
)

from app.dependencies.auth import (
    require_internal_key
)

from app.services.user_service import get_user

from app.services.quiz_service import (
    get_quiz_history
)

from app.services.interview_service import (
    get_interview_history
)


router = APIRouter(
    prefix="/learning",
    tags=["Learning"],
    dependencies=[
        Depends(require_internal_key)
    ]
)


async def ensure_user_exists(telegram_id):

    user = await get_user(telegram_id)

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )


@router.get("/{telegram_id}/quizzes")
async def quiz_history(
    telegram_id: int = Path(
        gt=0,
        le=9223372036854775807
    )
):

    await ensure_user_exists(telegram_id)

    quizzes = await get_quiz_history(
        telegram_id
    )

    results = []

    for quiz in quizzes:

        total = quiz["total_questions"]

        score = quiz["score"]

        results.append({

            "id": str(quiz["_id"]),

            "subject_id": quiz["subject_id"],

            "topic": quiz["topic"],

            "difficulty": quiz["difficulty"],

            "score": score,

            "total_questions": total,

            "accuracy": round(
                score / total * 100, 2
            ) if total else 0,

            "completed_at": quiz["completed_at"]
        })

    return {
        "total": len(results),
        "quizzes": results
    }


@router.get("/{telegram_id}/interviews")
async def interview_history(
    telegram_id: int = Path(
        gt=0,
        le=9223372036854775807
    )
):

    await ensure_user_exists(telegram_id)

    interviews = await get_interview_history(
        telegram_id
    )

    results = []

    for interview in interviews:

        results.append({

            "id": str(interview["_id"]),

            "subject_id": interview["subject_id"],

            "topic": interview["topic"],

            "score": interview["evaluation"]["score"],

            "completed_at": interview["completed_at"]
        })

    return {
        "total": len(results),
        "interviews": results
    }
