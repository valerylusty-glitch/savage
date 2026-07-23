from telegram.ext import ContextTypes, CommandHandler
from telegram import Update
import html


async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>Usage :</b> `/translate [text]`</blockquote>"
        )
        return

    texte = " ".join(context.args).upper()
    leet_dict = {"A": "4", "E": "3", "I": "1", "O": "0", "T": "7", "S": "5", "B": "8", "G": "9"}
    leet_text = "".join(leet_dict.get(char, char) for char in texte)

    await update.message.reply_html(
        f"<blockquote>📟 <b>CYBER-TRANSLATION :</b>\n\n<code>{html.escape(leet_text)}</code></blockquote>"
    )


translate_handler = CommandHandler("translate", translate)

