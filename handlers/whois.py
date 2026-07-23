import whois
import html
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode


async def whois_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavageWhois — Error:</b>\n"
            "Please provide a domain name.\n"
            "👉 <i>Example: <code>/whois google.com</code></i></blockquote>"
        )
        return

    domain = context.args[0].replace("https://", "").replace("http://", "").split("/")[0]

    status_msg = await update.message.reply_html(
        f"<blockquote>📡 <b>SavageWhois: Querying global WHOIS databases for <code>{html.escape(domain)}</code>...</b></blockquote>"
    )

    try:
        w = whois.whois(domain)

        registrar = w.registrar or "Not specified"
        creation_date = w.creation_date.strftime("%Y-%m-%d") if w.creation_date else "Unknown"
        expiration_date = w.expiration_date.strftime("%Y-%m-%d") if w.expiration_date else "Unknown"
        name_servers = ", ".join(w.name_servers) if w.name_servers else "Not found"
        org = w.org or "Hidden / Private"
        city = w.city or "Not specified"
        country = w.country or "Not specified"

        status = w.status[0] if isinstance(w.status, list) else w.status
        status = status or "Unknown"

        response = (
            f"<blockquote>🕵️‍♂️ <b>SAVAGE WHOIS — DOMAIN REPORT</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🌐 <b>Domain:</b> <code>{html.escape(domain)}</code>\n"
            f"🏢 <b>Registrar:</b> <code>{html.escape(registrar)}</code>\n"
            f"🗓 <b>Created:</b> <code>{creation_date}</code>\n"
            f"🚫 <b>Expires:</b> <code>{expiration_date}</code>\n"
            f"📡 <b>DNS Servers:</b> <code>{html.escape(name_servers)}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>OWNER INFO:</b>\n"
            f"• <b>Organization:</b> <code>{html.escape(org)}</code>\n"
            f"• <b>Location:</b> <code>{html.escape(city)}, {html.escape(country)}</code>\n"
            f"• <b>Status:</b> <code>{html.escape(status)}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 <i>Some info may be hidden by the hosting provider.</i></blockquote>"
        )

    except Exception as e:
        response = (
            f"<blockquote>❌ <b>SavageWhois — Error:</b>\n"
            f"Unable to query this domain or invalid domain.\n"
            f"<code>{html.escape(str(e))}</code></blockquote>"
        )

    await status_msg.edit_text(response, parse_mode=ParseMode.HTML, disable_web_page_preview=True)


whois_handler = CommandHandler("whois", whois_lookup)
