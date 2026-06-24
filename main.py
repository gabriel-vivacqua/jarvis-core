#!/usr/bin/env python3
import logging
import threading
import uvicorn
from dotenv import load_dotenv

load_dotenv()

from core.memory import init_db
from interfaces.rest_api import app, API_PORT
from interfaces.telegram_bot import run_bot

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("jarvis")


def start_api() -> None:
    uvicorn.run(app, host="0.0.0.0", port=API_PORT, log_level="warning")


def main() -> None:
    init_db()
    logger.info("Jarvis Core iniciando...")

    api_thread = threading.Thread(target=start_api, daemon=True)
    api_thread.start()
    logger.info(f"REST API na porta {API_PORT}")

    run_bot()


if __name__ == "__main__":
    main()
