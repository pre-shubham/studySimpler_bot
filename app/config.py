
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")

DATABASE_NAME = os.getenv(
    "DATABASE_NAME",
    "studySimpler"
)

if not MONGODB_URI:
    raise ValueError("MongoDB URI is missing")
