from telegram.ext import Application, MessageHandler
from database.db import engine, Base
from database import models

from telegram import PreCheckoutQuery, Message
from telegram.ext import PreCheckoutQueryHandler, MessageHandler, filters

# ----- Commandes Telegram ------
from handlers.start import start_handler
from handlers.infos import infos_handler
from handlers.profile import profil_handler
from handlers.kick import kick_handler
from handlers.ping import ping_handler
from handlers.translate import translate_handler


from handlers.ping_unpin import ( pin_handler, unpin_handler )
from handlers.IP import ip_handler
from handlers.sockets import socket_handler
from handlers.hashed import hashed_handler
from handlers.checkban import check_ban_handlers
from handlers.checkban_telegram import checkBan_telegram_handler
from handlers.broadcast import broadcast_conv_handler
from handlers.donate import (
    Donate_handler,
    precheckout_callback,
    successful_payment_callback
    
)
from handlers.checkban_insta import checkban_insta_handler
from handlers.subdomain import sub_domain_handler
from handlers.finduser import find_user_handler
from handlers.system import system_handler
from handlers.headers import header_handler
from handlers.whois import whois_handler
from handlers.source import source_handler
from handlers.sondage import sondage_handler
import logging

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

logger = logging.getLogger(__name__)




Base.metadata.create_all(engine)




import os

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Missing required environment variable: BOT_TOKEN")

app = Application.builder().token(TOKEN).build()


app.add_handler(
    start_handler
)

app.add_handler(
    infos_handler
)

app.add_handler(profil_handler)


app.add_handler(translate_handler)
app.add_handler(ping_handler)

app.add_handler(unpin_handler)
app.add_handler(pin_handler)

# --- Tools Hacking -----
app.add_handler(hashed_handler)
app.add_handler(ip_handler)
app.add_handler(socket_handler)
app.add_handler(sub_domain_handler)

app.add_handler(check_ban_handlers)
app.add_handler(checkBan_telegram_handler)
app.add_handler(broadcast_conv_handler)
app.add_handler(checkban_insta_handler)
app.add_handler(find_user_handler)

app.add_handler(system_handler)
app.add_handler(header_handler)

# --------- /whois /source /sondage -----
app.add_handler(whois_handler)
app.add_handler(source_handler)
app.add_handler(sondage_handler)

# --------- Donate -----
app.add_handler(Donate_handler)
app.add_handler(PreCheckoutQueryHandler(precheckout_callback))
app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))




print(" [ INFO ] SavageHack MD Online")

app.run_polling()
