
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator
)

from app.utils.constants import MAX_QUESTION_LENGTH


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    telegram_id: int = Field(
        gt=0,
        le=9223372036854775807
    )

    question: str = Field(
        min_length=1,
        max_length=MAX_QUESTION_LENGTH
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Question cannot be empty"
            )

        return value


class ChatResponse(BaseModel):

    answer: str

    plan: str

    daily_limit: int

    remaining_questions: int
