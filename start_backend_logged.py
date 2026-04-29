import uvicorn
import logging
from backend.app.main import app

logging.basicConfig(filename='backend_log.txt', level=logging.DEBUG)

if __name__ == "__main__":
    try:
        logging.info("Starting backend...")
        uvicorn.run(app, host="127.0.0.1", port=8001)
    except Exception as e:
        logging.exception("Backend failed to start")
