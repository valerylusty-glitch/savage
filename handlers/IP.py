import httpx  # already installed with python-telegram-bot
from telegram.ext import CommandHandler, ContextTypes
from telegram import Update


async def ip_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html("<blockquote>❌ <b>Usage :</b> `/ip [ip_address]`</blockquote>")
        return

    ip = context.args[0]
    await update.message.reply_html(
        "<blockquote>📡 <b>Querying the IP database...</b></blockquote>"
    )

    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(f"http://ip-api.com/json/{ip}")
            data = r.json()

        if data.get("status") == "fail":
            await update.message.reply_html(
                "<blockquote>❌ <b>Error :</b> Invalid IP address or not found.</blockquote>"
            )
            return

        reponse = (
            f"<blockquote>🌐 <b>IP GEOLOCATION — REPORT</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📍 <b>IP :</b> <code>{data.get('query')}</code>\n"
            f"🌍 <b>Country :</b> {data.get('country')} {data.get('countryCode')}\n"
            f"🏙 <b>City :</b> {data.get('city')}\n"
            f"🏢 <b>ISP (Provider) :</b> <code>{data.get('isp')}</code>\n"
            f"🛰 <b>Coordinates :</b> <code>{data.get('lat')}, {data.get('lon')}</code></blockquote>"
        )
        await update.message.reply_html(reponse)

    except Exception as e:
        await update.message.reply_html(f"<blockquote>❌ <b>Connection error :</b> {e}</blockquote>")


ip_handler = CommandHandler("ip", ip_lookup)

