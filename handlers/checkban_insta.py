from __future__ import annotations

import html
import logging

import httpx
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatMemberStatus
from telegram.ext import CommandHandler, ContextTypes

from config import CHANNEL_REQUIRED


async def check_insta_ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id if update.effective_user else None
    if user_id is None:
        await update.message.reply_html("<blockquote>❌ Invalid user.</blockquote>")
        return

    # 0) Vérifie que l'utilisateur est dans au moins un channel requis
    allowed_statuses = {ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER}
    ok = False

    for channel in CHANNEL_REQUIRED:
        try:
            member = await context.bot.get_chat_member(chat_id=channel, user_id=user_id)
            if member.status in allowed_statuses:
                ok = True
                break
        except Exception as e:
            logging.error(f"[checkban_insta] Channel verification error ({channel}): {e}")

    if not ok:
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
            "<blockquote>🔒 <b>SavageSystem — Access</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "❌ <b>Access denied:</b> You are not registered on our network.</blockquote>",
            reply_markup=InlineKeyboardMarkup(bouton_canal),
        )
        return

    # 1) Argument
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>Usage :</b> `/checkban_insta username_or_url`</blockquote>"
        )
        return

    raw = " ".join(context.args).strip()
    username = raw

    # Accept URL or @username
    if raw.startswith("https://www.instagram.com/"):
        username = raw.replace("https://www.instagram.com/", "", 1)
    if username.startswith("@"):
        username = username[1:]

    # remove trailing slash / path leftovers
    username = username.strip("/").split("?")[0].split("/")[0]

    msg = await update.message.reply_html(
        "<blockquote>📡 <b>Instagram check:</b> analyzing access…</blockquote>"
    )

    # Note: no truly reliable public endpoint to confirm "ban" deterministically.
    # We use a lightweight heuristic on the public page response.
    url = f"https://www.instagram.com/{html.escape(username)}/?__a=1&__d=dis"

    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=12) as client:
            r = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            text = r.text

        low = text.lower()

        if "login_required" in low or "please wait" in low:
            status = "⚠️ RESTRICTED / LOGIN REQUIRED"
            details = "The page returned a restriction/login wall; cannot confirm ban definitively."
        elif "not found" in low or "does not exist" in low:
            status = "❌ NOT FOUND"
            details = "Instagram indicates the account does not exist (or is unavailable)."
        elif "blocked" in low or "restriction" in low or "captcha" in low:
            status = "🔴 POSSIBLE BAN / RESTRICTION"
            details = "The response contains keywords suggesting restriction/ban."
        else:
            status = "🍀 ACTIVE (HEURISTIC)"
            details = "No obvious ban keywords found in the public response."

        response = (
            "<blockquote>"
            "<b>INSTAGRAM OSINT — CHECK</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>Target:</b> <code>@{html.escape(username)}</code>\n"
            f"📊 <b>Status:</b> <b>{status}</b>\n\n"
            f"ℹ️ <i>{html.escape(details)}</i>"
            "</blockquote>"
        )

    except Exception as e:
        response = (
            "<blockquote>❌ <b>Network Error:</b>\n"
            f"<code>{html.escape(str(e))}</code></blockquote>"
        )

    await msg.edit_text(response, parse_mode="HTML")


checkban_insta_handler = CommandHandler("checkban_insta", check_insta_ban)
