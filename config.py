


import os

# Load .env automatically (so os.getenv() can read your secrets)
try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    # If python-dotenv isn't installed, the bot will still work when env vars
    # are exported manually.
    pass


ID_ADMINS = 8817993331



def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


# Telethon (API credentials) - values must be provided via env vars
API_ID = int(_require_env("API_ID"))
API_HASH = _require_env("API_HASH")


# ------ Channels ---------

CHANNEL_SUPPORT = os.getenv("CHANNEL_SUPPORT", "@SavageHackZzzzzzzzzzzzzzzzz777")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "@SavageHackZzzzzzzzzzzzzzzzz777")


# ------ Channel ReQUIRED ---------


CHANNEL_REQUIRED = [
    "@SavageHackZzzzzzzzzzzzzzzzzz777", 
    "@Xavierdevchannel1", 
    "@sinlust66"
]



# ---------- End ----------------


VERSION_BOT = 1.0

# ---- USERNAME ------
DEV_USERNAME = "@Savage_HackzzzzzzZ"
DEV_LINK_USERNAME = "https://t.me/Savage_HackzzzzzzZ"

# ------ Section Bot ------
BOT_NAME = "SavageHack MD"
BOT_USERNAME = "@SavageHack_MD_ZZZZZ_BOT"
BOT_LINK = "https://t.me/SavageHack_MD_ZZZZZ_BOT"
