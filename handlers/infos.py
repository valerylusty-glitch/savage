from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from config import VERSION_BOT, DEV_LINK_USERNAME
import time
from database.db import SessionLocal
from database.models import User

START_TIME = time.time()


def user_count():
    db = SessionLocal()
    return db.query(User).count()


def get_uptime_string() -> str:
    uptime_seconds = int(time.time() - START_TIME)
    days = uptime_seconds // 86400
    hours = (uptime_seconds % 86400) // 3600
    minutes = (uptime_seconds % 3600) // 60
    seconds = uptime_seconds % 60
    return f"{days}d, {hours}h, {minutes}m, {seconds}s"


async def info__cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uptime = get_uptime_string()

    text = f"""
<blockquote>
╭━━━『 <b>SavageHack MD</b> 』━━━╮
┃
┃ <i>⚡ Version : {VERSION_BOT}</i>
┃ <i>🔥 Status : Online</i>
┃ <i>👤 Users : {user_count()}</i>
┃ <i>🍀 Total Commands: 15+</i>
┃ <i>⏱ Uptime : {uptime}</i>
┃ <i>👨‍💻 Authors : {DEV_LINK_USERNAME}</i>
┃
╰━━━━━━━━━━━━━━━╯
</blockquote>
"""

    await update.message.reply_text(text, parse_mode="HTML")


infos_handler = CommandHandler("info", info__cmd)

