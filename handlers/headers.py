from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode

import httpx

async def headers_scanner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html("<blockquote>❌ <b>SavageHeaders — Erreur :</b>\nVeuillez fournir un site.\n👉 <i>Exemple : `/headers google.com`</i></blockquote>")
        return

    site = context.args[0]
    # On s'assure d'avoir le http:// devant
    if not site.startswith("http"):
        site = "https://" + site

    status_msg = await update.message.reply_html(f"<blockquote>📡 <b>SavageHeaders : Récupération des métadonnées de <code>{site}</code>...</b></blockquote>")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(site, timeout=5.0)
            headers = response.headers

        # Récupération des technos souvent exposées
        serveur = headers.get("Server", "Masqué / Protégé 🛡")
        powered_by = headers.get("X-Powered-By", "Non exposé")
        protection = "Cloudflare / Reverse Proxy 🛡" if "cf-ray" in headers or "cloudflare" in serveur.lower() else "Aucune (Direct IP) ⚠️"

        reponse = (
            f"<blockquote>🖥 <b>SAVAGE HEADERS — WEB DETECT</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🌐 <b>Target :</b> <code>{site}</code>\n"
            f"⚙️  <b>Server :</b> <code>{serveur}</code>\n"
            f"🔌  <b>Technology :</b> <code>{powered_by}</code>\n"
            f"🛡 <b>Security :</b> <code>{protection}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📄 <b>RAW HEADERS (EXTRAIT) :</b>\n"
            f"<pre>"
            f"Cache-Control: {headers.get('Cache-Control', 'N/A')[:30]}\n"
            f"Content-Type: {headers.get('Content-Type', 'N/A')[:30]}\n"
            f"X-Frame-Options: {headers.get('X-Frame-Options', 'MANQUANT ⚠️')}\n"
            f"X-XSS-Protection: {headers.get('X-XSS-Protection', 'MANQUANT ⚠️')}\n"
            f"</pre></blockquote>"
        )

    except Exception as e:
        reponse = f"<blockquote>❌ <b>SavageHeaders — Erreur :</b>\nImpossible d'analyser le site. <code>{str(e)}</code></blockquote>"

    await status_msg.edit_text(reponse, parse_mode=ParseMode.HTML)



header_handler = CommandHandler("headers", headers_scanner)