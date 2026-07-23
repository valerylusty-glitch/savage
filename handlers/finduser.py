from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode
import httpx
import asyncio
import html

# Liste des plateformes à scanner avec leurs URLs de profil
PLATFORMS = {
    "GitHub": "https://github.com/{}",
    "Pinterest": "https://www.pinterest.com/{}/",
    "Linktree": "https://linktr.ee/{}",
    "Roblox": "https://www.roblox.com/user.aspx?username={}",
    "Pastebin": "https://pastebin.com/u/{}",
    "SoundCloud": "https://soundcloud.com/{}",
}

async def check_platform(client, name, url_template, username):
    """Vérifie si un profil existe sur une plateforme donnée"""
    url = url_template.format(username)
    try:
        response = await client.get(url, timeout=5.0, follow_redirects=True)
        # Si le site répond 200 OK, c'est que le profil existe probablement
        if response.status_code == 200:
            return name, url
        return name, None
    except Exception:
        return name, None

async def finduser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavageHunt — Erreur :</b>\n"
            "Veuillez fournir un pseudonyme à traquer.\n"
            "👉 <i>Exemple : `/finduser SavageHackZz`</i></blockquote>"
        )
        return

    username = context.args[0].replace("@", "")
    status_msg = await update.message.reply_html(f"<blockquote>🔍 <b>SavageHunt : Traque du sujet <code>{username}</code> sur le Clear Web...</b></blockquote>")

    reponse = (
        f"<blockquote>🔍 <b>SAVAGE HUNT — OSINT USERNAME REPORT</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Target :</b> <code>{username}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>RESULTS OF THE TRACKING :</b>\n"
    )

    any_found = False
    
    # Utilisation d'un client HTTP unique pour scanner toutes les plateformes en même temps
    async with httpx.AsyncClient() as client:
        tasks = [check_platform(client, name, url, username) for name, url in PLATFORMS.items()]
        results = await asyncio.gather(*tasks)

    for name, url in results:
        if url:
            any_found = True
            reponse += f"✅ <b>{name} :</b> <a href='{url}'>Profile found</a>\n"
        else:
            reponse += f"❌ <b>{name} :</b> <i>Not found</i>\n"

    if not any_found:
        reponse += "\n🕵️‍♂️ <i>No public profile identified for this username.</i>"
    else:
        reponse += "\n💡 <i>Note: The results depend on the public visibility of the profiles.</i>"

    reponse += "</blockquote>"

    await status_msg.edit_text(reponse, parse_mode=ParseMode.HTML, disable_web_page_preview=True)





find_user_handler = CommandHandler("finduser", finduser)