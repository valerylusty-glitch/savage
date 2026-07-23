from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode
import socket
import asyncio
import html

# Liste des sous-domaines les plus ciblés par les hackers
SUBDOMAINS_LIST = ["www", "mail", "dev", "api", "admin", "test", "vpn", "secure", "shop", "ftp"]

async def verifier_sous_domaine(sub: str, domaine: str) -> str | None:
    """Tente de résoudre un sous-domaine en adresse IP de manière asynchrone"""
    try:
        loop = asyncio.get_running_loop()
        # Résolution DNS asynchrone pour ne pas ralentir le bot
        resultats = await loop.getaddrinfo(f"{sub}.{domaine}", None, family=socket.AF_INET)
        return resultats[0][4][0] # Renvoie la première adresse IP trouvée
    except Exception:
        return None

async def subdomains_finder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavageRecon — Erreur :</b>\n"
            "Veuillez fournir un domaine cible.\n"
            "👉 <i>Exemple : `/subdomains google.com`</i></blockquote>"
        )
        return

    # Nettoyage de l'URL pour garder juste le domaine
    domaine = context.args[0].replace("https://", "").replace("http://", "").split("/")[0]
    
    status_msg = await update.message.reply_html(f"<blockquote>🛰 <b>SavageRecon : Recherche de sous-domaines sur <code>{domaine}</code>...</b></blockquote>")

    reponse = (
        f"<blockquote>🛰 <b>SAVAGE RECON — SUBDOMAINS FINDER</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌐 <b>Cible :</b> <code>{domaine}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>SERVEURS IDENTIFIÉS (ACTIVE SERVERS) :</b>\n"
    )

    any_found = False

    # On lance la vérification pour chaque sous-domaine de notre liste
    for sub in SUBDOMAINS_LIST:
        ip = await verifier_sous_domaine(sub, domaine)
        if ip:
            any_found = True
            reponse += f"🟢 <code>{sub}.{domaine}</code> ➜ <code>{ip}</code>\n"
        else:
            reponse += f"🔴 <code>{sub}.{domaine}</code> ➜ <i>Inactif</i>\n"

    if not any_found:
        reponse += "\n🔒 <i>Aucun sous-domaine public trouvé pour cette cible.</i>"

    reponse += "</blockquote>"

    await status_msg.edit_text(reponse, parse_mode=ParseMode.HTML)




sub_domain_handler = CommandHandler("subdomain", subdomains_finder)