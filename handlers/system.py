from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
import psutil
import platform
from telegram.constants import ParseMode
import time


START_TIME = time.time()


def get_uptime_string() -> str:
    uptime_seconds = int(time.time() - START_TIME)
    days = uptime_seconds // 86400
    hours = (uptime_seconds % 86400) // 3600
    minutes = (uptime_seconds % 3600) // 60
    seconds = uptime_seconds % 60
    return f"{days}d, {hours}h, {minutes}m, {seconds}s"


async def system_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 1. Envoyer un message d'attente
    status_msg = await update.message.reply_html("<blockquote>⚡️ <b>SavageSystem : Interrogation de la machine hôte...</b></blockquote>")

    try:
        # 2. Récupération des infos système de ta machine
        system_os = platform.system()
        os_release = platform.release()
        
        # CPU (processeur)
        cpu_usage = psutil.cpu_percent(interval=0.5)
        cpu_count = psutil.cpu_count(logical=True)
        
        # RAM (mémoire vive)
        ram = psutil.virtual_memory()
        ram_total = ram.total / (1024 ** 3)  # Convertir en Giga-octets (Go)
        ram_used = ram.used / (1024 ** 3)
        ram_percent = ram.percent
        
        # DISQUE (espace de stockage)
        disque = psutil.disk_usage('/')
        disk_total = disque.total / (1024 ** 3)
        disk_used = disque.used / (1024 ** 3)
        disk_percent = disque.percent

        # 3. Formatage de la réponse finale en Blockquote
        reponse = (
            f"<blockquote>🖥 <b>SAVAGE SYSTEM — HOST MONITOR</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🌐 <b>OS :</b> <code>{system_os} {os_release}</code>\n"
            f"⚙️ <b>Procesor :</b> <code>{cpu_count} Threads</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>MACHINES LOAD:</b>\n\n"
            f"🧠 <b>CPU Usage :</b> <code>{cpu_usage}%</code>\n"
            f"📟 <b>RAM Usage :</b> <code>{ram_used:.2f} Go / {ram_total:.2f} Go ({ram_percent}%)</code>\n"
            f"💾 <b>Disk :</b> <code>{disk_used:.2f} Go / {disk_total:.2f} Go ({disk_percent}%)</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🤖 <b>Bot Uptime :</b> <code>{get_uptime_string()}</code></blockquote>"
        )

    except Exception as e:
        reponse = f"<blockquote>❌ <b>SavageSystem — Erreur :</b>\n<code>{str(e)}</code></blockquote>"

    # 4. Modifier le message d'attente par le rapport final
    await status_msg.edit_text(reponse, parse_mode=ParseMode.HTML)



system_handler = CommandHandler("system", system_stats)