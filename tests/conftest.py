import logging

import pytest

from backup.logger import LOGGER_NAME


@pytest.fixture(autouse=True)
def close_log_handlers():
    """Ferme les fichiers de logs ouverts par un test (important sous Windows)."""
    yield
    logger = logging.getLogger(LOGGER_NAME)
    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)
