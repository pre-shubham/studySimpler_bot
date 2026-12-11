
import logging
import time
import uuid

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from fastapi.responses import JSONResponse

from app.config import (
    API_ENV,
    API_DOCS_ENABLED,
    validate_api_config
)

from app.database import (
    connect_db,
    close_db
)

from app.routers import (
    health,
    users,
    chat,
    subjects,
    learning,
    admin
)


logging.basicConfig(
    level=logging.INFO
)

logger = logging.getLogger(__name__)


# Application lifecycle

@asynccontextmanager
async def lifespan(app: FastAPI):

    validate_api_config()

    try:

        await connect_db()

        logger.info(
            "StudySimpler API started"
        )

        yield

    finally:

        await close_db()

        logger.info(
            "StudySimpler API stopped"
        )


# Create FastAPI application

app = FastAPI(

    title="StudySimpler API",

    description=(
        "Internal backend API for "
        "StudySimplerBot learning platform."
    ),

    version="1.0.0",

    lifespan=lifespan,

    docs_url=(
        "/docs"
        if API_DOCS_ENABLED
        else None
    ),

    redoc_url=(
        "/redoc"
        if API_DOCS_ENABLED
        else None
    ),

    openapi_url=(
        "/openapi.json"
        if API_DOCS_ENABLED
        else None
    ),

    debug=False
)


# Request logging middleware

@app.middleware("http")
async def request_middleware(
    request: Request,
    call_next
):

    request_id = uuid.uuid4().hex

    request.state.request_id = request_id

    start_time = time.perf_counter()

    try:

        response = await call_next(
            request
        )

    except Exception as error:

        logger.error(

            "Request failed: id=%s type=%s",

            request_id,

            type(error).__name__
        )

        response = JSONResponse(

            status_code=500,

            content={
                "detail": "Internal server error",
                "request_id": request_id
            }
        )

    duration = (
        time.perf_counter() - start_time
    ) * 1000

    response.headers["X-Request-ID"] = (
        request_id
    )

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    response.headers["Cache-Control"] = (
        "no-store"
    )

    logger.info(

        "request_id=%s method=%s status=%s duration_ms=%.2f",

        request_id,

        request.method,

        response.status_code,

        duration
    )

    return response


# Root endpoint

@app.get("/", tags=["General"])
async def root():

    return {

        "service": "StudySimpler API",

        "version": "1.0.0",

        "status": "running"
    }


# Register public health endpoints

app.include_router(
    health.router
)


# Register versioned internal APIs

app.include_router(
    users.router,
    prefix="/api/v1"
)

app.include_router(
    chat.router,
    prefix="/api/v1"
)

app.include_router(
    subjects.router,
    prefix="/api/v1"
)

app.include_router(
    learning.router,
    prefix="/api/v1"
)

app.include_router(
    admin.router,
    prefix="/api/v1"
)
