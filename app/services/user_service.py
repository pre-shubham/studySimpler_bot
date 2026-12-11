
from datetime import datetime, timezone

from pymongo import ReturnDocument

from app.database import users_collection
from app.models.user import create_user_document


async def register_user(telegram_user):

    user_data = create_user_document(
        telegram_id=telegram_user.id,
        first_name=telegram_user.first_name,
        username=telegram_user.username
    )

    updated_fields = {
        "first_name": telegram_user.first_name,
        "username": telegram_user.username,
        "last_active": datetime.now(timezone.utc)
    }

    new_fields = {
        key: value
        for key, value in user_data.items()
        if key not in updated_fields
    }

    user = await users_collection.find_one_and_update(
        {"telegram_id": telegram_user.id},

        {
            "$setOnInsert": new_fields,
            "$set": updated_fields
        },

        upsert=True,

        return_document=ReturnDocument.AFTER
    )

    return user


async def get_user(telegram_id):

    return await users_collection.find_one({
        "telegram_id": telegram_id
    })


async def get_total_users():

    return await users_collection.count_documents({})
