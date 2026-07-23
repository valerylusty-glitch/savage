import html
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler


async def sondage_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Create a custom poll. Usage: /sondage Question? | Option1 | Option2 | Option3"""

    if not context.args or len(context.args) < 1:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavagePoll — Error:</b>\n"
            "Please provide a question and options separated by <code>|</code>.\n"
            "👉 <i>Example: <code>/sondage Who created the bot? | SavageHack | LordShadow | NexusDev</code></i></blockquote>"
        )
        return

    full_text = " ".join(context.args)
    parts = [p.strip() for p in full_text.split("|")]

    # Need at least 1 question + 2 options for a valid poll
    if len(parts) < 3:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavagePoll — Error:</b>\n"
            "You need at least a question and 2 options.\n"
            "👉 <i>Example: <code>/sondage Color? | Red | Blue | Green</code></i></blockquote>"
        )
        return

    question = parts[0]
    options = parts[1:]

    # Telegram limits polls to a maximum of 10 options
    if len(options) > 10:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavagePoll — Error:</b>\n"
            "Maximum 10 options allowed per poll.</blockquote>"
        )
        return

    await update.message.reply_poll(
        question=question,
        options=options,
        is_anonymous=False,        # Everyone can see who voted
        allows_multiple_answers=False,
        open_period=None,          # Stays open forever
    )


sondage_handler = CommandHandler("sondage", sondage_command)
