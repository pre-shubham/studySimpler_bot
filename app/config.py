
import os
from dotenv import load_dotenv

load_dotenv()


INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY")

ADMIN_API_KEY = os.getenv("ADMIN_API_KEY")

API_ENV = os.getenv(
    "API_ENV",
    "development"
)

API_DOCS_ENABLED = (
    os.getenv(
        "API_DOCS_ENABLED",
        "false"
    ).lower() == "true"
)


def validate_api_config():

    if not INTERNAL_API_KEY:
        raise ValueError(
            "INTERNAL_API_KEY is missing"
        )

    if not ADMIN_API_KEY:
        raise ValueError(
            "ADMIN_API_KEY is missing"
        )

    if len(INTERNAL_API_KEY) < 32:
        raise ValueError(
            "Internal API key is too short"
        )

    if len(ADMIN_API_KEY) < 32:
        raise ValueError(
            "Admin API key is too short"
        )

    if INTERNAL_API_KEY == ADMIN_API_KEY:
        raise ValueError(
            "Internal and admin keys must be different"
        )

    if API_ENV not in ("development", "production"):
        raise ValueError("Invalid API environment")

    if API_ENV == "production" and API_DOCS_ENABLED:
        raise ValueError(
            "Disable API documentation in production"
        )


MONGODB_URI = os.getenv("MONGODB_URI")

DATABASE_NAME = os.getenv(
    "DATABASE_NAME",
    "studySimpler"
)

if not MONGODB_URI:
    raise ValueError("MongoDB URI is missing")
