import logging, os
LOG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs", "app.log"))
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
def setup_logging():
    logging.basicConfig(level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()])
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
