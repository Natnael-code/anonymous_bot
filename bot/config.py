import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
CLAIM_SECRET = os.getenv("CLAIM_SECRET", "friend2026").strip()
TARGET_CHAT_ID = os.getenv("TARGET_CHAT_ID", "").strip()
TARGET_USERNAME = os.getenv("TARGET_USERNAME", "").strip().lstrip("@")
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
PORT = int(os.getenv("PORT", "10000"))
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "anon_secret_token").strip()