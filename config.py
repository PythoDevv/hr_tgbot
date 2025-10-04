import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
# Default admin ID
DEFAULT_ADMIN_ID = 935795577
# Load admin IDs from environment and add default admin
env_admin_ids = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
ADMIN_IDS = list(set(env_admin_ids + [DEFAULT_ADMIN_ID]))  # Remove duplicates

# Database settings
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "hr_bot_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DATABASE_URL = os.getenv("DATABASE_URL", "")
# Validation settings
MIN_SALARY = 100000
MAX_SALARY = 500000000
