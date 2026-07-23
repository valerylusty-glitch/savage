from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from database.models import User
from database.db import SessionLocal
from config import DEV_USERNAME, VERSION_BOT, BOT_NAME
import time
import datetime
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

START_TIME = time.time()


def get_uptime_string() -> str:
    uptime_seconds = int(time.time() - START_TIME)
    days = uptime_seconds // 86400
    hours = (uptime_seconds % 86400) // 3600
    minutes = (uptime_seconds % 3600) // 60
    seconds = uptime_seconds % 60
    return f"{days}d, {hours}h, {minutes}m, {seconds}s"




async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Enregistrer l'utilisateur à l'entrée du bot (pour stats uniques)
    tg_user = update.effective_user
    if tg_user:
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.telegram_id == tg_user.id).first()
            if not user:
                user = User(telegram_id=tg_user.id, last_action=None)
                db.add(user)
            # On met aussi last_action pour avoir un suivi si tu veux plus tard
            user.last_action = datetime.datetime.utcnow()
            db.commit()
        finally:
            db.close()

    uptime = get_uptime_string()

    menu = (

        f"<b>▢ {BOT_NAME}</b>\n"
        f"<blockquote>"
        f"├── ▢ <b>Bot Name :</b> {BOT_NAME}\n"
        f"├── ▢ <b>Version :</b> {VERSION_BOT}\n"
        f"├── ▢ <b>Uptime :</b> {uptime}\n"
        f"└── ▢ <b>Author :</b> {DEV_USERNAME}\n\n"
        
        f"<b>▢ Commands</b>\n"
        f"├── ▢ /start\n"
        f"├── ▢ /me\n"
        f"├── ▢ /ping\n"
        f"├── ▢ /info\n"
        f"├── ▢ /translate\n"
        f"├── ▢ /checkban\n"
        f"├── ▢ /checkban_tg\n"
        f"├── ▢ /ip\n"
        f"├── ▢ /socket\n"
        f"└── ▢ /hash\n\n"
        
        f"<b>▢ Tools Menu</b>\n"
        f"├── ▢ /kick\n"
        f"├── ▢ /sondage\n"
        f"├── ▢ /whois\n"
        f"├── ▢ /source\n"
        f"├── ▢ /finduser\n"
        f"├── ▢ /headers\n"
        f"├── ▢ /subdomain\n"
        f"├── ▢ /system\n"
        f"├── ▢ /checkban_insta\n"
        f"</blockquote>"
    )
    
    # --- Image de démarrage (assets/start.jpg) ---
    image_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "start.jpg")

    keyboard = [
        [
            InlineKeyboardButton(
                text="channel",
                url=f"https://t.me/SavageHackZzzzzzzzzzzzzzzzzz777",
            ),
            InlineKeyboardButton(
                text="support ",
                url=f"https://t.me/sinlust66",
            ),
        ],
        [
            InlineKeyboardButton(
                "support", 
                url="https://t.me/+YRvTaqtPmA80ZTQ1"
            ),
            InlineKeyboardButton(
                "support",
                url="https://t.me/Xavierdevchannel1"
            ),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if os.path.exists(image_path):
        with open(image_path, "rb") as photo:
            await update.message.reply_photo(
                photo=photo,
                caption=menu,
                reply_markup=reply_markup,
                parse_mode="HTML",
            )
    else:
        # fallback texte si l'image est introuvable
        await update.message.reply_html(menu, reply_markup=reply_markup, disable_web_page_preview=True)


start_handler = CommandHandler("start", start)
