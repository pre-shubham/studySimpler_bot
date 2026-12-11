
import asyncio

from fastapi import (
    APIRouter,
    HTTPException
)

from app.database import client


router = APIRouter(
    tags=["Health"]
)


@router.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "service": "StudySimpler API"
    }


@router.get("/ready")
async def readiness_check():

    try:

        await asyncio.wait_for(
            client.admin.command("ping"),
            timeout=3
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )

    return {
        "status": "ready",
        "database": "connected"
    }
