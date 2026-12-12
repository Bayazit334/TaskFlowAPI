
import logging

from app.config import settings


def configure_logging() -> None:
    log_level = settings.LOG_LEVEL.upper()

    valid_levels = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }

    if log_level not in valid_levels:
        raise ValueError(
            f"Недопустимый уровень логирования: {log_level}. "
            f"Допустимые значения: {', '.join(valid_levels)}"
        )

    logging.basicConfig(
        level=valid_levels[log_level],
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


logger = logging.getLogger("taskflow")
