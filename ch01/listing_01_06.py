# Listing 1.6  Setting up logging for a package  (ch01/listing_01_06.py)
import logging

logger = logging.getLogger("wbclient")


def configure_logging(level: int = logging.INFO) -> None:
    """Send log records to the terminal with their level and source."""
    logging.basicConfig(level=level, format="%(levelname)s %(name)s: %(message)s")


def load(rows: int) -> None:
    """Pretend to load some rows, logging what happens."""
    logger.info("Loading %d rows", rows)
    if rows == 0:
        logger.warning("No rows to load")


if __name__ == "__main__":
    configure_logging()
    load(1200)
    load(0)
    logger.debug("Not shown, because the level is INFO")
