import html
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from telegram.constants import ParseMode
from config import ID_ADMINS, CHANNEL_USERNAME

# ── Conversation states ──────────────────────────────────────────
CHOOSE_CONTENT, ADD_BUTTONS, CONFIRM_SEND = range(3)

# ── Admin check ──────────────────────────────────────────────────
async def _is_admin(user_id: int) -> bool:
    return user_id == ID_ADMINS


# ── Keyboards ────────────────────────────────────────────────────
def _buttons_menu():
    keyboard = [
        [
            InlineKeyboardButton("➕ Add Button", callback_data="bc_add_btn"),
            InlineKeyboardButton("⏭️ Skip", callback_data="bc_skip_btn"),
        ],
        [InlineKeyboardButton("❌ Cancel", callback_data="bc_cancel")],
    ]
    return InlineKeyboardMarkup(keyboard)


def _confirm_menu():
    keyboard = [
        [
            InlineKeyboardButton("🚀 Send Broadcast", callback_data="bc_confirm"),
            InlineKeyboardButton("❌ Cancel", callback_data="bc_cancel"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


# ── Start ────────────────────────────────────────────────────────
async def bc_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not await _is_admin(user_id):
        await update.message.reply_html(
            "<blockquote>🚫 <b>ACCESS DENIED:</b> This command is reserved for System Administrators.</blockquote>"
        )
        return ConversationHandler.END

    context.user_data.clear()

    await update.message.reply_html(
        "<blockquote>📡 <b>SavageBroadcast — Wizard v2.0</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Step 1/3 — Send me the <b>content</b> you want to broadcast.\n\n"
        "You can send:\n"
        "• 📝 <b>Text message</b>\n"
        "• 🖼 <b>Photo</b> (with optional caption)\n"
        "• 🎥 <b>Video</b> (with optional caption)</blockquote>"
    )
    return CHOOSE_CONTENT


# ── Receive content ──────────────────────────────────────────────
async def bc_receive_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    context.user_data["chat_id"] = msg.chat_id
    context.user_data["msg_id"] = msg.message_id

    if msg.photo:
        context.user_data["type"] = "photo"
        context.user_data["file_id"] = msg.photo[-1].file_id
        context.user_data["caption"] = msg.caption_html if msg.caption else ""
    elif msg.video:
        context.user_data["type"] = "video"
        context.user_data["file_id"] = msg.video.file_id
        context.user_data["caption"] = msg.caption_html if msg.caption else ""
    elif msg.text:
        context.user_data["type"] = "text"
        context.user_data["text"] = msg.text_html
    else:
        await update.message.reply_html(
            "<blockquote>❌ <b>Unsupported content type.</b>\n"
            "Please send a <b>text</b>, <b>photo</b>, or <b>video</b>.</blockquote>"
        )
        return CHOOSE_CONTENT

    await update.message.reply_html(
        "<blockquote>✅ <b>Content saved!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Step 2/3 — Do you want to add <b>interactive buttons</b> (URL links) to your broadcast?\n"
        "You can add as many as you'd like.</blockquote>",
        reply_markup=_buttons_menu(),
    )
    return ADD_BUTTONS


# ── Button callback handler ──────────────────────────────────────
async def bc_button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "bc_cancel":
        await query.edit_message_text(
            "<blockquote>❌ <b>Broadcast cancelled.</b>\nTemporary data has been cleared.</blockquote>",
            parse_mode=ParseMode.HTML,
        )
        context.user_data.clear()
        return ConversationHandler.END

    if query.data == "bc_skip_btn":
        context.user_data["buttons"] = None
        return await _show_preview(query, context)

    if query.data == "bc_add_btn":
        await query.edit_message_text(
            "<blockquote>⌨️ <b>Add a Button</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "Send the button in this format:\n\n"
            "👉 <code>Button Label | https://your-link.com</code>\n\n"
            "You can send multiple by replying again after each one.\n"
            "When done, type <b>/done</b></blockquote>",
            parse_mode=ParseMode.HTML,
        )
        context.user_data["buttons"] = context.user_data.get("buttons") or []
        return ADD_BUTTONS

    if query.data == "bc_confirm":
        await _send_broadcast(query, context)
        return ConversationHandler.END

    return ADD_BUTTONS


# ── Receive button text ──────────────────────────────────────────
async def bc_receive_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if text.lower() == "/done":
        if not context.user_data.get("buttons"):
            context.user_data["buttons"] = None
        return await _show_preview(update, context)

    parts = [p.strip() for p in text.split("|")]
    if len(parts) != 2 or not parts[1].startswith("http"):
        await update.message.reply_html(
            "<blockquote>❌ <b>Invalid format!</b>\n"
            "Use: <code>Button Label | https://your-link.com</code>\n\n"
            "Type <b>/done</b> when you're finished adding buttons.</blockquote>"
        )
        return ADD_BUTTONS

    label, url = parts[0], parts[1]
    context.user_data["buttons"].append(InlineKeyboardButton(label, url=url))

    buttons_count = len(context.user_data["buttons"])
    await update.message.reply_html(
        f"<blockquote>✅ <b>Button #{buttons_count} added!</b>\n"
        f"Label: <code>{html.escape(label)}</code>\n"
        f"URL: <code>{html.escape(url)}</code>\n\n"
        f"Send another or type <b>/done</b> to finish.</blockquote>"
    )
    return ADD_BUTTONS


# ── Show preview ─────────────────────────────────────────────────
async def _show_preview(source, context: ContextTypes.DEFAULT_TYPE):
    msg_type = context.user_data.get("type")
    raw_buttons = context.user_data.get("buttons")

    # Build keyboard markup
    markup = None
    if raw_buttons:
        # Group buttons 2 per row
        rows = []
        row = []
        for btn in raw_buttons:
            row.append(btn)
            if len(row) == 2:
                rows.append(row)
                row = []
        if row:
            rows.append(row)
        markup = InlineKeyboardMarkup(rows)

    preview_header = "📢 <b>BROADCAST PREVIEW</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n"

    if isinstance(source, Update):
        msg = source.message
    else:
        msg = source

    await msg.reply_html("<blockquote>⏳ <b>Generating preview...</b></blockquote>")

    try:
        if msg_type == "photo":
            caption = f"<blockquote>{preview_header}{context.user_data.get('caption', '')}</blockquote>"
            await msg.reply_photo(
                photo=context.user_data["file_id"],
                caption=caption,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
            )
        elif msg_type == "video":
            caption = f"<blockquote>{preview_header}{context.user_data.get('caption', '')}</blockquote>"
            await msg.reply_video(
                video=context.user_data["file_id"],
                caption=caption,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
            )
        else:
            text = f"<blockquote>{preview_header}{context.user_data.get('text', '')}</blockquote>"
            await msg.reply_html(text=text, reply_markup=markup)
    except Exception as e:
        await msg.reply_html(
            f"<blockquote>❌ <b>Preview error:</b> <code>{html.escape(str(e))}</code></blockquote>"
        )
        return ConversationHandler.END

    # Show confirm prompt
    if isinstance(source, Update):
        await source.message.reply_html(
            "<blockquote>👀 <b>Step 3/3 — Confirm Broadcast</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "Review the preview above carefully.\n"
            "Click <b>Send Broadcast</b> to deliver to all users + channel.\n"
            "Click <b>Cancel</b> to abort.</blockquote>",
            reply_markup=_confirm_menu(),
        )
    else:
        await source.reply_html(
            "<blockquote>👀 <b>Step 3/3 — Confirm Broadcast</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "Review the preview above carefully.\n"
            "Click <b>Send Broadcast</b> to deliver to all users + channel.\n"
            "Click <b>Cancel</b> to abort.</blockquote>",
            reply_markup=_confirm_menu(),
        )

    return CONFIRM_SEND


# ── Final send ───────────────────────────────────────────────────
async def _send_broadcast(query, context: ContextTypes.DEFAULT_TYPE):
    await query.edit_message_text(
        "<blockquote>🚀 <b>SavageBroadcast: Deploying broadcast to all users...</b></blockquote>",
        parse_mode=ParseMode.HTML,
    )

    msg_type = context.user_data.get("type")
    raw_buttons = context.user_data.get("buttons")

    # Build keyboard markup
    markup = None
    if raw_buttons:
        rows = []
        row = []
        for btn in raw_buttons:
            row.append(btn)
            if len(row) == 2:
                rows.append(row)
                row = []
        if row:
            rows.append(row)
        markup = InlineKeyboardMarkup(rows)

    # Get all users from DB + channel
    from database.db import SessionLocal
    from database.models import User

    db = SessionLocal()
    try:
        users = db.query(User).all()
        chat_ids = [u.telegram_id for u in users]
        chat_ids.append(query.message.chat_id)

        if CHANNEL_USERNAME and CHANNEL_USERNAME.startswith("@"):
            try:
                channel_info = await context.bot.get_chat(CHANNEL_USERNAME)
                chat_ids.append(channel_info.id)
            except Exception:
                logging.warning(f"Could not add channel {CHANNEL_USERNAME} to broadcast.")

        sent = 0
        failed = 0

        for chat_id in set(chat_ids):
            try:
                if msg_type == "photo":
                    caption = f"<blockquote>📢 <b>SavageBroadcast</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n{context.user_data.get('caption', '')}</blockquote>"
                    await context.bot.send_photo(
                        chat_id=chat_id,
                        photo=context.user_data["file_id"],
                        caption=caption,
                        parse_mode=ParseMode.HTML,
                        reply_markup=markup,
                    )
                elif msg_type == "video":
                    caption = f"<blockquote>📢 <b>SavageBroadcast</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n{context.user_data.get('caption', '')}</blockquote>"
                    await context.bot.send_video(
                        chat_id=chat_id,
                        video=context.user_data["file_id"],
                        caption=caption,
                        parse_mode=ParseMode.HTML,
                        reply_markup=markup,
                    )
                else:
                    text = f"<blockquote>📢 <b>SavageBroadcast</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n{context.user_data.get('text', '')}</blockquote>"
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=text,
                        parse_mode=ParseMode.HTML,
                        reply_markup=markup,
                        disable_web_page_preview=True,
                    )
                sent += 1
                await asyncio.sleep(0.05)
            except Exception as e:
                failed += 1
                logging.error(f"Broadcast error for {chat_id}: {e}")
                if "FloodWait" in str(e):
                    await asyncio.sleep(5)

        report = (
            f"<blockquote>✅ <b>SavageBroadcast — Final Report</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📤 <b>Sent:</b> <code>{sent}</code>\n"
            f"❌ <b>Failed:</b> <code>{failed}</code>\n"
            f"👥 <b>Total targets:</b> <code>{len(set(chat_ids))}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 <i>Broadcast completed successfully.</i></blockquote>"
        )
        await query.message.reply_html(report)

    finally:
        db.close()

    context.user_data.clear()


# ── Cancel ────────────────────────────────────────────────────────
async def bc_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_html(
        "<blockquote>❌ <b>Broadcast wizard cancelled.</b>\nTemporary data cleared.</blockquote>"
    )
    context.user_data.clear()
    return ConversationHandler.END


# ── Conversation handler ─────────────────────────────────────────
broadcast_conv_handler = ConversationHandler(
    entry_points=[CommandHandler("broadcast", bc_start)],
    states={
        CHOOSE_CONTENT: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, bc_receive_content),
            MessageHandler(filters.PHOTO, bc_receive_content),
            MessageHandler(filters.VIDEO, bc_receive_content),
        ],
        ADD_BUTTONS: [
            CallbackQueryHandler(bc_button_callback, pattern="^bc_"),
            MessageHandler(filters.TEXT & ~filters.COMMAND, bc_receive_button),
            MessageHandler(filters.COMMAND & filters.Regex("^/done$"), bc_receive_button),
        ],
        CONFIRM_SEND: [
            CallbackQueryHandler(bc_button_callback, pattern="^bc_"),
        ],
    },
    fallbacks=[CommandHandler("cancel", bc_cancel)],
    allow_reentry=True,
)
