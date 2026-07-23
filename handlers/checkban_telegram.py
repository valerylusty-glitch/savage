from telegram.ext import CommandHandler, ContextTypes
from telegram.constants import ChatMemberStatus
from telegram.constants import ParseMode

from telethon import TelegramClient
from telethon.errors import PhoneNumberBannedError, PhoneNumberInvalidError

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
import logging
import time
import datetime

from config import CHANNEL_REQUIRED, API_ID, API_HASH, ID_ADMINS
from database.db import SessionLocal
from database.models import User

TWO_HOURS_SECONDS = 2 * 60 


async def est_abonne_canal(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if user is member/admin/owner in AT LEAST 1 required channel."""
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
            continue

    return False


def _cooldown_remaining(user: User | None, now_ts: int) -> int:
    if not user or not user.last_action:
        return 0
    last_ts = int(user.last_action.timestamp())
    elapsed = now_ts - last_ts
    remain = TWO_HOURS_SECONDS - elapsed
    return max(0, remain)


def _format_seconds(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}h {m}m"
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"


async def CheckBan_Number_telegram(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    is_admin = (user_id == ID_ADMINS)

    # ── 1. Channel subscription check (skip for admin) ─────────
    if not is_admin:
        if not await est_abonne_canal(user_id, context):
            buttons = [
                [
                    InlineKeyboardButton(
                        f"📢 Join {channel}",
                        url=f"https://t.me/{channel.replace('@', '')}",
                    )
                ]
                for channel in CHANNEL_REQUIRED
            ]
            await update.message.reply_html(
                "<blockquote>🔒 <b>SavageSystem — Access Restricted</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━\n"
                "❌ <b>Access denied:</b> You are not registered on our network.\n\n"
                "To unlock the bot's OSINT tools, you must join our channels.\n"
                "It's free and takes 2 seconds.</blockquote>",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
            return

        # ── 2. Cooldown (2h) for non-admin users ──────────────
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.telegram_id == user_id).first()
            now_ts = int(time.time())
            remaining = _cooldown_remaining(user, now_ts)
            if remaining > 0:
                await update.message.reply_html(
                    f"<blockquote>⏳ <b>Please wait</b>\n"
                    f"Cooldown: <b>{_format_seconds(remaining)}</b> remaining.</blockquote>"
                )
                return

            if not user:
                user = User(telegram_id=user_id, last_action=None)
                db.add(user)

            user.last_action = datetime.datetime.utcnow()
            db.commit()
        finally:
            db.close()

    # ── 3. Check that a phone number was provided ──────────────
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavageBan — Error:</b>\n"
            "Please provide a phone number.\n"
            "👉 <i>Example: <code>/checkban_tg +33612345678</code></i></blockquote>"
        )
        return

    numero = "".join(context.args).replace(" ", "")
    status_msg = await update.message.reply_html(
        "<blockquote>📡 <b>Connecting to Telegram MTProto servers...</b></blockquote>"
    )

    # ── 4. Check the number via Telethon ───────────────────────
    client = TelegramClient("SavageHackZzMD", API_ID, API_HASH)

    try:
        await client.connect()
        await client.send_code_request(numero)

        # If we get here, the number is NOT banned
        statut = "🟢 CLEAN / ACTIVE"
        details = "The phone number is valid and is not restricted by Telegram."

    except PhoneNumberBannedError:
        statut = "🔴 BANNED FROM TELEGRAM"
        details = "This phone number has been permanently banned from Telegram servers."

    except PhoneNumberInvalidError:
        statut = "❌ INVALID NUMBER"
        details = "The phone number format is incorrect or the number does not exist."

    except Exception as e:
        statut = "⚠️ ANALYSIS ERROR"
        details = f"Unable to verify: {str(e)}"

    finally:
        await client.disconnect()

    # ── 5. Send the result (always — even if clean / not banned) ─
    reponse = (
        f"<blockquote>🔍 <b>SAVAGE SYSTEM — REAL OSINT REPORT</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📱 <b>Number :</b> <code>{numero}</code>\n"
        f"📡 <b>Server :</b> <code>Telegram Production Cluster</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>RESULT :</b>\n"
        f"👉 <b>{statut}</b>\n\n"
        f"ℹ️ <i>{details}</i></blockquote>"
    )

    await status_msg.edit_text(reponse, parse_mode=ParseMode.HTML)


checkBan_telegram_handler = CommandHandler("checkban_tg", CheckBan_Number_telegram)

