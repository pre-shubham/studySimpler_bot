
from datetime import datetime, timezone

from bson import ObjectId

from pymongo import ReturnDocument

from app.database import quizzes_collection

from app.models.quiz import create_quiz_document

from app.services.gemini_service import generate_answer

from app.utils.prompts import build_quiz_prompt

from app.utils.ai_json import (
    parse_ai_json,
    validate_quiz
)


async def get_active_quiz(telegram_id):

    return await quizzes_collection.find_one({
        "telegram_id": telegram_id,
        "status": "active"
    })


async def create_quiz(
    telegram_id,
    subject_id,
    subject_name,
    topic,
    difficulty,
    count
):

    existing = await get_active_quiz(telegram_id)

    if existing:
        raise ValueError("An active quiz already exists")

    prompt = build_quiz_prompt(
        subject=subject_name,
        topic=topic,
        difficulty=difficulty,
        count=count
    )

    response = await generate_answer(prompt)

    data = parse_ai_json(response)

    questions = validate_quiz(data, count)

    quiz = create_quiz_document(
        telegram_id=telegram_id,
        subject_id=subject_id,
        topic=topic,
        difficulty=difficulty,
        questions=questions
    )

    result = await quizzes_collection.insert_one(
        quiz
    )

    quiz["_id"] = result.inserted_id

    return quiz


async def submit_answer(
    telegram_id,
    quiz_id,
    question_index,
    selected_index
):

    if not ObjectId.is_valid(quiz_id):
        return None

    if not 0 <= selected_index <= 3:
        return None

    quiz = await quizzes_collection.find_one({
        "_id": ObjectId(quiz_id),
        "telegram_id": telegram_id,
        "status": "active",
        "current_index": question_index
    })

    if quiz is None:
        return None

    if not 0 <= question_index < quiz["total_questions"]:
        return None

    question = quiz["questions"][question_index]

    is_correct = (
        selected_index == question["correct_index"]
    )

    next_index = question_index + 1

    completed = (
        next_index == quiz["total_questions"]
    )

    now = datetime.now(timezone.utc)

    fields = {
        "updated_at": now
    }

    if completed:

        fields["status"] = "completed"

        fields["completed_at"] = now

    updated_quiz = await quizzes_collection.find_one_and_update(
        {
            "_id": ObjectId(quiz_id),
            "telegram_id": telegram_id,
            "status": "active",
            "current_index": question_index
        },
        {
            "$inc": {
                "current_index": 1,
                "score": int(is_correct)
            },
            "$push": {
                "answers": selected_index
            },
            "$set": fields
        },
        return_document=ReturnDocument.AFTER
    )

    if updated_quiz is None:
        return None

    return {
        "quiz": updated_quiz,
        "correct": is_correct,
        "correct_answer": question["options"][
            question["correct_index"]
        ],
        "explanation": question["explanation"]
    }


async def cancel_quiz(telegram_id):

    result = await quizzes_collection.update_one(
        {
            "telegram_id": telegram_id,
            "status": "active"
        },
        {
            "$set": {
                "status": "cancelled",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.modified_count == 1


async def get_quiz_history(telegram_id):

    cursor = quizzes_collection.find({
        "telegram_id": telegram_id,
        "status": "completed"
    }).sort(
        "completed_at", -1
    ).limit(10)

    return await cursor.to_list(length=10)
