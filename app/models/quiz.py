
from datetime import datetime, timezone


def create_quiz_document(
    telegram_id,
    subject_id,
    topic,
    difficulty,
    questions
):

    now = datetime.now(timezone.utc)

    return {
        "telegram_id": telegram_id,

        "subject_id": subject_id,

        "topic": topic,

        "difficulty": difficulty,

        "questions": questions,

        "current_index": 0,

        "answers": [],

        "score": 0,

        "total_questions": len(questions),

        "status": "active",

        "created_at": now,

        "updated_at": now,

        "completed_at": None
    }
