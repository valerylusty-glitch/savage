from telegram import Update
from telegram.ext import CommandHandler, ContextTypes
import socket


async def dns_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html("<blockquote>❌ <b>Usage :</b> `/socket [site.com]`</blockquote>")
        return

    domaine = context.args[0].replace("https://", "").replace("http://", "").split("/")[0]

    try:
        # Get the real server IP address
        ip_serveur = socket.gethostbyname(domaine)

        reponse = (
            f"<blockquote>📡 <b>SAVAGE DNS RESOLVER</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🌐 <b>Domain :</b> <code>{domaine}</code>\n"
            f"🔌 <b>Server IP :</b> <code>{ip_serveur}</code>\n"
            f"🤖 <b>Status :</b> <code>Online / Active</code></blockquote>"
        )
        await update.message.reply_html(reponse)
    except Exception:
        await update.message.reply_html(
            "<blockquote>❌ <b>Error :</b> Unable to resolve this domain.</blockquote>"
        )


socket_handler = CommandHandler("socket", dns_lookup)

