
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


async def connect_db():

    await client.admin.command("ping")

    await users_collection.create_index(
        "telegram_id",
        unique=True
    )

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

    print("MongoDB connected successfully")


async def close_db():

    await client.close()

    print("MongoDB connection closed")
