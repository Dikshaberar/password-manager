import os
from datetime import datetime

LOG_PATH = "data/login_attempts.log"


def log_attempt(success: bool, reason: str = "") -> None:
    # Create data folder if somehow missing
    os.makedirs("data", exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status = "SUCCESS" if success else "FAILED"
    line = f"[{timestamp}]  {status}"

    if reason:
        line += f"  —  {reason}"

    with open(LOG_PATH, "a") as f:
        f.write(line + "\n")


def read_log() -> str:
    if not os.path.exists(LOG_PATH):
        return "No login attempts logged yet."

    with open(LOG_PATH, "r") as f:
        return f.read()