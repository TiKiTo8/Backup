"""Journalisation : console et fichier."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER_NAME = "backup"
MAX_BYTES = 1_000_000
BACKUP_COUNT = 3


def setup_logging(log_file: Path, level: str = "INFO") -> logging.Logger:
    """Configure le logger « backup » : console (stderr) et fichier tournant.

    Chaque module du paquet (backup.scanner, backup.db...) n'a qu'à faire
    ``log = logging.getLogger(__name__)`` : ses messages arrivent ici.
    Appeler la fonction plusieurs fois ne duplique pas les messages.
    """
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)
    logger.propagate = False
    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)

    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("%(levelname)-8s %(message)s"))

    log_file.parent.mkdir(parents=True, exist_ok=True)
    file = RotatingFileHandler(
        log_file, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding="utf-8"
    )
    file.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)-8s %(name)s: %(message)s")
    )

    logger.addHandler(console)
    logger.addHandler(file)
    return logger
