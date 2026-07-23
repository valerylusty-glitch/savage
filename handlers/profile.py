from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler
from database.models import User
from database.db  import SessionLocal
import html

async def info_profil(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    
    has_photo = "No"
    try:
        photos = await context.bot.get_user_profile_photos(user_id=user_id, limit=1)
        if photos.total_count > 0:
            has_photo = f"Yes ({photos.total_count})"
    except Exception:
        has_photo = "Inaccessible"

    bio = "N/A"
    try:
        chat_info = await context.bot.get_chat(chat_id=user_id)
        if chat_info.bio:
            bio = chat_info.bio
    except Exception:
        bio = "Inaccessible"

    
    keyboard = [
        [
            InlineKeyboardButton(
                text="Open Profile",
                url=f"tg://user?id={user_id}",
            ),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)



    reponse = (
        f"<blockquote>👤 <b>User Information</b>\n"
        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
        f"👤 <b>First Name:</b> {html.escape(user.first_name)}\n"
        f"👥 <b>Last Name:</b> {html.escape(user.last_name or 'N/A')}\n"
        f"🔗 <b>Username:</b> @{user.username or 'N/A'}\n"
        f"🌐 <b>DC ID:</b> 1 (Simulé)\n"
        f"🖼 <b>Photo:</b> {has_photo}\n"
        f"⭐️ <b>Premium:</b> {'Yes' if user.is_premium else 'No'}\n"
        f"🤖 <b>Bot:</b> {'Yes' if user.is_bot else 'No'}\n"
        f"✅ <b>Verified:</b> No\n"
        f"🌍 <b>Language:</b> <code>{user.language_code or 'fr'}</code>\n"
        f"🗓 <b>Registration Date:</b> ~2023+\n"
        f"🔗 <b>Permanent Link:</b> <a href='tg://user?id={user_id}'>Click here</a>\n"
        f"📝 <b>Bio:</b> <code>{html.escape(bio)}</code></blockquote>"
    )
    await update.message.reply_text(reponse, reply_markup=reply_markup, parse_mode="HTML", disable_web_page_preview=True)

    
    
profil_handler = CommandHandler("me", info_profil)