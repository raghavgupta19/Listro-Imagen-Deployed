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

# HTML/Playwright overlay feature flag
# Set to True to use new HTML-based rendering, False for legacy PIL overlay
USE_HTML_OVERLAY = os.getenv("USE_HTML_OVERLAY", "true").lower() == "true"

# Service account path
SERVICE_ACCOUNT_FILE = os.path.join(
    os.path.dirname(__file__),
    "service_account.json"
)
