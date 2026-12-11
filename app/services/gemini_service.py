
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.utils.prompts import SYSTEM_PROMPT

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL")

if not API_KEY or not MODEL:
    raise ValueError("Missing Gemini configuration")

client = genai.Client(api_key=API_KEY)


async def generate_answer(question):

    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,
            max_output_tokens=2048
        )
    )

    return response.text or "No answer was generated."
