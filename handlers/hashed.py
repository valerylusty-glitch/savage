from telegram.ext import ContextTypes, CommandHandler
from telegram import Update
import html
import hashlib


async def hash_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html("<blockquote>❌ <b>Usage :</b> `/hash [text]`</blockquote>")
        return

    texte = " ".join(context.args)

    # Compute real hashes in Python
    md5_hash = hashlib.md5(texte.encode("utf-8")).hexdigest()
    sha256_hash = hashlib.sha256(texte.encode("utf-8")).hexdigest()

    reponse = (
        f"<blockquote>🔑 <b>HASH GENERATOR</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 <b>Text :</b> <code>{html.escape(texte)}</code>\n"
        f"🔹 <b>MD5 :</b> <code>{md5_hash}</code>\n"
        f"🔹 <b>SHA-256 :</b> <code>{sha256_hash}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ <i>A hash is one-way, impossible to decode without brute force.</i></blockquote>"
    )
    await update.message.reply_html(reponse)


hashed_handler = CommandHandler("hash", hash_text)

