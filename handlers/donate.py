import html
import logging
from telegram import Update, LabeledPrice
from telegram.ext import ContextTypes, CommandHandler
from config import DEV_USERNAME


async def donate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Different donation amounts (in Telegram Stars)
    # 50 Stars ≈ ~$0.50, 100 Stars ≈ ~$1.00, 500 Stars ≈ ~$5.00
    prices = [
        LabeledPrice(label="Small Coffee ☕️", amount=50),       # 50 Stars
        LabeledPrice(label="Generous tip 🔥", amount=100),      # 100 Stars
        LabeledPrice(label="Support the Developer 👑", amount=500),  # 500 Stars
    ]

    await context.bot.send_invoice(
        chat_id=update.effective_chat.id,
        title="Support for the SavageHack MD Developer",
        description="Make a donation to support the development and hosting of the SavageHack MD bot. Your generosity is greatly appreciated!",
        payload=f"developer_donation_user_{update.effective_user.id}",  # Unique ID to track who donated
        currency="XTR",  # Telegram Stars currency code
        prices=prices,
        need_name=False,
        need_email=False,
        is_flexible=False,
    )


async def precheckout_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Accept all pre-checkout queries (including donations)"""
    query = update.pre_checkout_query
    if query is None:
        logging.error("precheckout_callback: no pre_checkout_query found.")
        return
    await query.answer(ok=True)


async def successful_payment_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Thank-you message after a donation is received"""
    user = update.effective_user

    # Use effective_message to be safe
    msg = update.effective_message
    if msg is None or msg.successful_payment is None:
        logging.error("successful_payment_callback: no successful_payment data found.")
        return

    total_stars = msg.successful_payment.total_amount
    payload = msg.successful_payment.invoice_payload

    if "developer_donation" in payload:
        await msg.reply_html(
            f"<blockquote>🙏 <b>THANK YOU {html.escape(user.first_name)} !</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👑 <b>Tip received :</b> <code>{total_stars} Stars</code>\n\n"
            f"Your generosity helps keep SavageHack MD online and "
            f"develop new elite tools!\n"
            f"<i>Eternal respect from the developer : {DEV_USERNAME}</i></blockquote>"
        )
    else:
        # Fallback for future paid products
        await msg.reply_html(
            f"<blockquote>✅ <b>Payment of {total_stars} Stars received !</b></blockquote>"
        )


# ── Exported handlers ────────────────────────────────────────────
Donate_handler = CommandHandler("donate", donate_command)
 