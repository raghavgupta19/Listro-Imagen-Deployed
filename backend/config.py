import os
import logging
from dotenv import load_dotenv

load_dotenv()

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] - %(message)s"
)

logger = logging.getLogger("listro-imagen")

# JPEG constraints
MIN_JPEG_KB = 101
MAX_JPEG_KB = 199

# Service account path
SERVICE_ACCOUNT_FILE = os.path.join(
    os.path.dirname(__file__),
    "service_account.json"
)
