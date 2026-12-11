
from datetime import datetime, timezone


def create_interview_document(
    telegram_id,
    subject_id,
    topic,
    question_data
):

    now = datetime.now(timezone.utc)

    return {
        "telegram_id": telegram_id,

        "subject_id": subject_id,

        "topic": topic,

        "question": question_data["question"],

        "expected_answer": question_data["expected_answer"],

        "key_points": question_data["key_points"],

        "student_answer": None,

        "evaluation": None,

        "status": "waiting_answer",

        "created_at": now,

        "updated_at": now,

        "completed_at": None
    }
