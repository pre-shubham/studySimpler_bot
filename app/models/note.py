
from datetime import datetime, timezone


def create_note_document(
    subject_id,
    topic,
    mode,
    content,
    prompt_version,
    model
):

    return {
        "subject_id": subject_id,

        "topic": topic,

        "mode": mode,

        "content": content,

        "language": "english",

        "prompt_version": prompt_version,

        "model": model,

        "views": 0,

        "created_at": datetime.now(timezone.utc)
    }
