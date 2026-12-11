
import os
import logging

from pymongo.errors import DuplicateKeyError

from app.database import notes_collection

from app.models.note import create_note_document

from app.services.gemini_service import generate_answer

from app.utils.subjects import SUBJECTS, NOTE_MODES

from app.utils.prompts import (
    build_notes_prompt,
    NOTE_PROMPT_VERSION
)


logger = logging.getLogger(__name__)


async def get_or_generate_notes(
    subject_id,
    topic_index,
    mode
):

    # Validate subject

    subject = SUBJECTS.get(subject_id)

    if subject is None:
        raise ValueError("Invalid subject")

    # Validate topic

    if not 0 <= topic_index < len(subject["topics"]):
        raise ValueError("Invalid topic")

    # Validate learning format

    if mode not in NOTE_MODES:
        raise ValueError("Invalid learning mode")

    topic = subject["topics"][topic_index]

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    query = {
        "subject_id": subject_id,
        "topic": topic,
        "mode": mode,
        "language": "english",
        "prompt_version": NOTE_PROMPT_VERSION,
        "model": model
    }

    # Step 1: Search existing notes

    cached_note = await notes_collection.find_one(
        query
    )

    if cached_note:

        logger.info("Notes cache hit")

        await notes_collection.update_one(
            query,
            {"$inc": {"views": 1}}
        )

        return {
            "content": cached_note["content"],
            "cached": True
        }

    # Step 2: Generate notes if not found

    logger.info("Notes cache miss")

    prompt = build_notes_prompt(
        subject=subject["name"],
        topic=topic,
        mode=mode
    )

    content = await generate_answer(prompt)

    if not content or not content.strip():

        raise ValueError("Empty AI response")

    # Step 3: Create note document

    note = create_note_document(
        subject_id=subject_id,
        topic=topic,
        mode=mode,
        content=content,
        prompt_version=NOTE_PROMPT_VERSION,
        model=model
    )

    # Step 4: Store in MongoDB

    try:

        await notes_collection.update_one(
            query,
            {
                "$setOnInsert": note
            },
            upsert=True
        )

    except DuplicateKeyError:

        # Another request may have saved
        # the same notes simultaneously.
        pass

    saved_note = await notes_collection.find_one(
        query
    )

    if saved_note is None:
        raise RuntimeError("Notes could not be saved")

    await notes_collection.update_one(
        query,
        {"$inc": {"views": 1}}
    )

    return {
        "content": saved_note["content"],
        "cached": False
    }
