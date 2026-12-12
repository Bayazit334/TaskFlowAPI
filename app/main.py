
import logging

from fastapi import FastAPI, Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.logging_config import configure_logging, logger
from app.routers import users, projects, labels, tasks, comments


configure_logging()

app = FastAPI(
    title="TaskFlow API",
    description="REST API для управления командными задачами",
    version="1.0.0"
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.debug(
        "Входящий запрос: %s %s",
        request.method,
        request.url.path
    )

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "Ошибка при обработке запроса: %s %s",
            request.method,
            request.url.path
        )
        raise

    if response.status_code >= 500:
        logger.error(
            "Запрос завершился с ошибкой: %s %s, статус: %s",
            request.method,
            request.url.path,
            response.status_code
        )
    elif response.status_code >= 400:
        logger.warning(
            "Запрос отклонён: %s %s, статус: %s",
            request.method,
            request.url.path,
            response.status_code
        )
    else:
        logger.info(
            "Запрос выполнен: %s %s, статус: %s",
            request.method,
            request.url.path,
            response.status_code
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
        logger.critical("База данных недоступна", exc_info=True)
        raise
