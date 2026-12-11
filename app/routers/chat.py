
import asyncio
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.dependencies.auth import (
    require_internal_key
)

from app.schemas.chat import (
    ChatRequest,
    ChatResponse
)

from app.services.user_service import get_user

from app.services.gemini_service import (
    generate_answer
)

from app.services.usage_service import (
    get_usage_summary
)

from app.utils.learning import (
    run_learning_task,
    QuotaExceeded
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/chat",
    tags=["AI Chat"],
    dependencies=[
        Depends(require_internal_key)
    ]
)


# Temporary process-level concurrency limit.
# Distributed limits will be added later.

ai_semaphore = asyncio.Semaphore(5)


async def generate_chat_answer(question):

    answer = await asyncio.wait_for(
        generate_answer(question),
        timeout=90
    )

    if (
        not isinstance(answer, str)
        or not answer.strip()
    ):

        raise ValueError(
            "Empty AI response"
        )

    return answer


@router.post(
    "",
    response_model=ChatResponse
)
async def chat(request: ChatRequest):

    user = await get_user(
        request.telegram_id
    )

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not user["is_active"]:

        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    try:

        await asyncio.wait_for(
            ai_semaphore.acquire(),
            timeout=2
        )

    except TimeoutError:

        raise HTTPException(
            status_code=503,
            detail="Server is busy. Try again later.",
            headers={"Retry-After": "5"}
        )

    try:

        answer = await run_learning_task(

            request.telegram_id,

            lambda: generate_chat_answer(
                request.question
            )
        )

    except QuotaExceeded:

        raise HTTPException(
            status_code=429,
            detail="Daily question limit reached"
        )

    except TimeoutError:

        raise HTTPException(
            status_code=504,
            detail="AI response timed out"
        )

    except Exception as error:

        logger.error(
            "Chat API failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI answer"
        )

    finally:

        ai_semaphore.release()

    updated_user = await get_user(
        request.telegram_id
    )

    if updated_user is None:

        raise HTTPException(
            status_code=404,
            detail="User no longer exists"
        )

    stats = get_usage_summary(
        updated_user
    )

    return ChatResponse(

        answer=answer,

        plan=stats["plan"],

        daily_limit=stats["daily_limit"],

        remaining_questions=stats["remaining"]
    )
