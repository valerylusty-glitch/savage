from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
import time

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    debut = time.time()
    msg = await update.message.reply_html("<blockquote>⚡ <b>SavagePing : Waiting for the paquet...</b></blockquote>")
    fin = time.time()
    latence = (fin - debut) * 1000
    await msg.edit_text(f"<blockquote>🏓 <b>PONG !</b>\n⏱ <b>Latence :</b> <code>{latence:.2f} ms</code></blockquote>", parse_mode="HTML")


ping_handler = CommandHandler("ping", ping)