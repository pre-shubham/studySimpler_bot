
from datetime import datetime, timezone

from bson import ObjectId

from pymongo import ReturnDocument

from app.database import interviews_collection

from app.models.interview import (
    create_interview_document
)

from app.services.gemini_service import generate_answer

from app.utils.prompts import (
    build_interview_prompt,
    build_evaluation_prompt
)

from app.utils.ai_json import (
    parse_ai_json,
    validate_interview,
    validate_evaluation
)


async def get_active_interview(telegram_id):

    return await interviews_collection.find_one({
        "telegram_id": telegram_id,
        "status": {
            "$in": [
                "waiting_answer",
                "evaluating"
            ]
        }
    })


async def create_interview(
    telegram_id,
    subject_id,
    subject_name,
    topic
):

    existing = await get_active_interview(
        telegram_id
    )

    if existing:
        raise ValueError("Active interview exists")

    prompt = build_interview_prompt(
        subject_name,
        topic
    )

    response = await generate_answer(prompt)

    data = validate_interview(
        parse_ai_json(response)
    )

    interview = create_interview_document(
        telegram_id,
        subject_id,
        topic,
        data
    )

    result = await interviews_collection.insert_one(
        interview
    )

    interview["_id"] = result.inserted_id

    return interview


async def claim_interview_answer(
    telegram_id,
    student_answer
):

    return await interviews_collection.find_one_and_update(
        {
            "telegram_id": telegram_id,
            "status": "waiting_answer"
        },
        {
            "$set": {
                "student_answer": student_answer,
                "status": "evaluating",
                "updated_at": datetime.now(timezone.utc)
            }
        },
        return_document=ReturnDocument.AFTER
    )


async def evaluate_interview(interview):

    prompt = build_evaluation_prompt(
        question=interview["question"],
        expected_answer=interview["expected_answer"],
        student_answer=interview["student_answer"]
    )

    response = await generate_answer(prompt)

    evaluation = validate_evaluation(
        parse_ai_json(response)
    )

    now = datetime.now(timezone.utc)

    result = await interviews_collection.update_one(
        {
            "_id": interview["_id"],
            "status": "evaluating"
        },
        {
            "$set": {
                "evaluation": evaluation,
                "status": "completed",
                "completed_at": now,
                "updated_at": now
            }
        }
    )

    if result.modified_count != 1:
        raise RuntimeError("Interview state changed")

    return evaluation


async def reset_interview(interview_id):

    await interviews_collection.update_one(
        {
            "_id": ObjectId(interview_id),
            "status": "evaluating"
        },
        {
            "$set": {
                "status": "waiting_answer",
                "student_answer": None,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )


async def cancel_interview(telegram_id):

    result = await interviews_collection.update_one(
        {
            "telegram_id": telegram_id,
            "status": "waiting_answer"
        },
        {
            "$set": {
                "status": "cancelled",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.modified_count == 1


async def get_interview_history(telegram_id):

    cursor = interviews_collection.find({
        "telegram_id": telegram_id,
        "status": "completed"
    }).sort(
        "completed_at", -1
    ).limit(10)

    return await cursor.to_list(length=10)
