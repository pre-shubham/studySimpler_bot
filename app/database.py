
from pymongo import AsyncMongoClient

from app.config import (
    MONGODB_URI,
    DATABASE_NAME
)


client = AsyncMongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

db = client[DATABASE_NAME]


users_collection = db["users"]

notes_collection = db["notes"]

quizzes_collection = db["quizzes"]

interviews_collection = db["interviews"]


async def connect_db():

    await client.admin.command("ping")

    # Users index

    await users_collection.create_index(
        "telegram_id",
        unique=True
    )

    # Study notes index

    await notes_collection.create_index(
        [
            ("subject_id", 1),
            ("topic", 1),
            ("mode", 1),
            ("language", 1),
            ("prompt_version", 1),
            ("model", 1)
        ],
        unique=True
    )

    # Quiz history index

    await quizzes_collection.create_index([
        ("telegram_id", 1),
        ("created_at", -1)
    ])

    # Only one active quiz per user

    await quizzes_collection.create_index(
        "telegram_id",
        unique=True,
        partialFilterExpression={
            "status": "active"
        },
        name="one_active_quiz"
    )

    # Interview history index

    await interviews_collection.create_index([
        ("telegram_id", 1),
        ("created_at", -1)
    ])

    # Only one unfinished interview per user

    await interviews_collection.create_index(
        "telegram_id",
        unique=True,
        partialFilterExpression={
            "status": {
                "$in": [
                    "waiting_answer",
                    "evaluating"
                ]
            }
        },
        name="one_active_interview"
    )

    print("MongoDB connected successfully")


async def close_db():

    await client.close()

    print("MongoDB connection closed")
