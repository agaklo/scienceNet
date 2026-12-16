"""Komunikaty aplikacji w terminalu – w tym samym formacie co komunikaty uvicorn („INFO:     …”)."""
import logging

from uvicorn.logging import DefaultFormatter

LOGGER_NAME = "sciencenet"


def setup_logging() -> None:
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:  # już skonfigurowane (np. po przeładowaniu --reload)
        return
    handler = logging.StreamHandler()
    handler.setFormatter(DefaultFormatter("%(levelprefix)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
