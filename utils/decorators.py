import functools
import os
import logging
from datetime import datetime
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "travel_system.log"), encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("TravelSystem")


def log_action(action_name: str = ""):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            name = action_name or func.__name__
            logger.info("▶ Starting  : %s | args=%s", name, str(args[1:])[:120])
            try:
                result = func(*args, **kwargs)
                logger.info("✔ Completed : %s", name)
                return result
            except Exception as exc:
                logger.error("✘ Failed    : %s | error=%s", name, exc)
                raise
        return wrapper
    return decorator


def validate_input(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (ValueError, TypeError) as exc:
            raise RuntimeError(f"Input validation failed: {exc}") from exc
    return wrapper
