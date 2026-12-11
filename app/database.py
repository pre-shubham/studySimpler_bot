
from pymongo import AsyncMongoClient

from app.config import MONGODB_URI, DATABASE_NAME


client = AsyncMongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

db = client[DATABASE_NAME]

users_collection = db["users"]


async def connect_db():

    await client.admin.command("ping")

    await users_collection.create_index(
        "telegram_id",
        unique=True
    )

    print("MongoDB connected successfully")


async def close_db():

    await client.close()

    print("MongoDB connection closed")
