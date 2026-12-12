
from fastapi import Depends, FastAPI, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.logging_config import configure_logging, logger
from app.routers import comments, labels, projects, tasks, users


configure_logging()

app = FastAPI(
    title="TaskFlow API",
    description="REST API for team task management",
    version="1.0.0",
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.debug(
        "Incoming request: %s %s",
        request.method,
        request.url.path,
    )

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "Error while processing request: %s %s",
            request.method,
            request.url.path,
        )
        raise

    if response.status_code >= 500:
        logger.error(
            "Server error: %s %s, status: %s",
            request.method,
            request.url.path,
            response.status_code,
        )
    elif response.status_code >= 400:
        logger.warning(
            "Request rejected: %s %s, status: %s",
            request.method,
            request.url.path,
            response.status_code,
        )
    else:
        logger.info(
            "Request completed: %s %s, status: %s",
            request.method,
            request.url.path,
            response.status_code,
        )

    return response


app.include_router(users.router)
app.include_router(projects.router)
app.include_router(labels.router)
app.include_router(tasks.router)
app.include_router(comments.router)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception:
        logger.critical("Database is unavailable", exc_info=True)
        raise
