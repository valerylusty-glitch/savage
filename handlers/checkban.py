from telegram.ext import CommandHandler, ContextTypes
from telegram.constants import ChatMemberStatus
from telegram.constants import ParseMode

import httpx

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
import logging

from config import CHANNEL_REQUIRED, CHANNEL_USERNAME, CHANNEL_SUPPORT


async def est_abonne_canal(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Vérifie si user est membre/admin/owner sur AU MOINS 1 des channels requis."""
    statuts_autorises = [
        ChatMemberStatus.MEMBER,
        ChatMemberStatus.ADMINISTRATOR,
        ChatMemberStatus.OWNER,
    ]

    for channel in CHANNEL_REQUIRED:
        try:
            membre = await context.bot.get_chat_member(chat_id=channel, user_id=user_id)
            if membre.status in statuts_autorises:
                return True
        except Exception as e:
            logging.error(f"Channel verification error ({channel}): {e}")

    return False


async def wpcheck(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # 1. Channel subscription check
    if not await est_abonne_canal(user_id, context):
        # Un bouton par channel requis
        bouton_canal = [
            [
                InlineKeyboardButton(
                    f"📢 Join {channel}",
                    url=f"https://t.me/{channel.replace('@', '')}",
                )
            ]
            for channel in CHANNEL_REQUIRED
        ]

        await update.message.reply_html(
            f"<blockquote>🔒 <b>SavageSystem — Access</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"❌ <b>Access denied:</b> You are not registered on our network.\n\n"
            f"To unlock the bot's OSINT tools, you must join our channels.\n"
            f"It's free and takes 2 seconds.</blockquote>",
            reply_markup=InlineKeyboardMarkup(bouton_canal),
        )
        return

    # 2. Continue WhatsApp check
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavageWhatsApp — Error:</b>\n"
            "Please provide a number in international format.\n"
            "👉 <i>Example: `/checkban +33612345678`</i></blockquote>"
        )
        return

    numero = "".join(context.args).replace(" ", "").replace("-", "").replace("+", "")
    status_msg = await update.message.reply_html(
        "<blockquote>⚡️ <b>SavageWhatsApp: Analyzing Meta servers...</b></blockquote>"
    )

    url = f"https://api.whatsapp.com/send/?phone={numero}&text&type=phone_number&app_absent=0"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, timeout=10.0)
            html_content = response.text

        if "n'est pas sur WhatsApp" in html_content or "isn't on WhatsApp" in html_content:
            statut = "📵 BANNED OR NOT FOUND"
            details = "This number was not found on Meta servers."
        else:
            statut = "🍀 CLEAN / ACTIVE"
            details = "This account is active and is not banned from WhatsApp."

        reponse = (
            f"<blockquote> <b>SAVAGE WHATSAPP — OSINT REPORT</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 <b>Number checked:</b> <code>+{numero}</code>\n"
            f"📊 <b>Status :</b> <b>{statut}</b>\n\n"
            f"ℹ️ <i>{details}</i></blockquote>"
        )

    except Exception as e:
        reponse = (
            "<blockquote>❌ <b>SavageWhatsApp — Network Error:</b>\n"
            f"<code>{str(e)}</code></blockquote>"
        )

    await status_msg.edit_text(reponse, parse_mode=ParseMode.HTML)


check_ban_handlers = CommandHandler("checkban", wpcheck)

