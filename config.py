import os
from typing import Optional

# Bot configuration
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "your_bot_token_here")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "your_admin_chat_id_here")

# Validate configuration
if BOT_TOKEN == "your_bot_token_here":
    raise ValueError("BOT_TOKEN environment variable must be set")

if ADMIN_CHAT_ID == "your_admin_chat_id_here":
    raise ValueError("ADMIN_CHAT_ID environment variable must be set")

# Convert admin chat ID to integer if it's a valid number
try:
    ADMIN_CHAT_ID = int(str(ADMIN_CHAT_ID))
except ValueError:
    # Keep as string if it's a username (starts with @)
    if not str(ADMIN_CHAT_ID).startswith('@'):
        raise ValueError("ADMIN_CHAT_ID must be a valid chat ID (number) or username (starting with @)")
