
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.dependencies.auth import (
    require_internal_key
)

from app.utils.subjects import (
    SUBJECTS,
    NOTE_MODES
)


router = APIRouter(
    prefix="/subjects",
    tags=["Subjects"],
    dependencies=[
        Depends(require_internal_key)
    ]
)


@router.get("")
async def list_subjects():

    subjects = []

    for subject_id, subject in SUBJECTS.items():

        subjects.append({

            "id": subject_id,

            "name": subject["name"],

            "icon": subject["icon"],

            "topic_count": len(
                subject["topics"]
            )
        })

    return {
        "total": len(subjects),
        "subjects": subjects
    }


@router.get("/{subject_id}/topics")
async def list_topics(subject_id: str):

    subject = SUBJECTS.get(subject_id)

    if subject is None:

        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    topics = [

        {
            "index": index,
            "name": topic
        }

        for index, topic in enumerate(
            subject["topics"]
        )
    ]

    return {

        "subject_id": subject_id,

        "subject": subject["name"],

        "topics": topics,

        "note_modes": NOTE_MODES
    }
