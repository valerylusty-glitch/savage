from telegram.ext import ContextTypes, CommandHandler
from telegram import Update
import html
from telegram import constants

ChatMemberStatus = constants.ChatMemberStatus


async def is_sender_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    if update.effective_chat.type == "private":
        return True

    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]


async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat

    if chat.type == "private":
        await update.message.reply_html(
            "<blockquote>❌ Command available only in a group.</blockquote>"
        )
        return

    if not await is_sender_admin(update, context):
        await update.message.reply_html(
            "<blockquote>🚫 Insufficient permissions. You are not an admin.</blockquote>"
        )
        return

    cible = await get_target_user(update, context)
    if not cible:
        await update.message.reply_html(
            "<blockquote>❌ <i>Please reply to the member's message to kick or provide their ID.</i></blockquote>"
        )
        return

    try:
        await context.bot.ban_chat_member(chat.id, cible.id)
        await context.bot.unban_chat_member(chat.id, cible.id)
        await update.message.reply_html(
            f"<blockquote>✈️ <b>Kick successful:</b> @{cible.username or cible.first_name} has been removed.</blockquote>"
        )
    except Exception as e:
        await update.message.reply_html(
            f"<blockquote>❌ <b>Error:</b> <code>{html.escape(str(e))}</code></blockquote>"
        )


kick_handler = CommandHandler("kick", kick)

