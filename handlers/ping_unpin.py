from telegram.ext import ContextTypes, CommandHandler
from telegram import Update


async def is_sender_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    if update.effective_chat.type == "private":
        return True

    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]


async def pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.type == "private":
        return

    if not await is_sender_admin(update, context):
        return

    if not update.message.reply_to_message:
        await update.message.reply_html(
            "<blockquote>❌ Reply to the message you want to pin.</blockquote>"
        )
        return

    try:
        await context.bot.pin_chat_message(chat.id, update.message.reply_to_message.message_id)
        await update.message.reply_html("<blockquote>📌 Message pinned successfully!</blockquote>")
    except Exception as e:
        await update.message.reply_html(f"<blockquote>❌ Error: {e}</blockquote>")


async def unpin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.type == "private":
        return

    if not await is_sender_admin(update, context):
        return

    try:
        await context.bot.unpin_chat_message(chat.id)
        await update.message.reply_html("<blockquote>📌 Message unpinned successfully!</blockquote>")
    except Exception as e:
        await update.message.reply_html(f"<blockquote>❌ Error: {e}</blockquote>")


pin_handler = CommandHandler("pin", pin)
unpin_handler = CommandHandler("unpin", unpin)

