import httpx
import os
import html
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode


async def get_source_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_html(
            "<blockquote>❌ <b>SavageCode — Error:</b>\n"
            "Please provide a URL and optionally the format.\n"
            "👉 <i>Examples: <code>/source google.com txt</code> or <code>/source google.com html</code> (default: txt)</i></blockquote>"
        )
        return

    url = context.args[0]
    if not url.startswith("http"):
        url = "https://" + url

    format_output = "txt"
    if len(context.args) > 1:
        if context.args[1].lower() in ["html", "txt"]:
            format_output = context.args[1].lower()
        else:
            await update.message.reply_html(
                "<blockquote>❌ <b>SavageCode:</b> Invalid format. Choose 'txt' or 'html'.</blockquote>"
            )
            return

    status_msg = await update.message.reply_html(
        f"<blockquote>💻 <b>SavageCode: Downloading source code from <code>{html.escape(url)}</code>...</b></blockquote>"
    )

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)

        base_file_name = f"source_{url.split('//')[-1].split('/')[0]}"
        output_file_name = f"{base_file_name}.{format_output}"

        with open(output_file_name, "w", encoding="utf-8") as f:
            f.write(response.text)

        with open(output_file_name, "rb") as f:
            await update.message.reply_document(
                document=f,
                caption=f"<blockquote>📄 <b>SAVAGE CODE — SOURCE FILE</b>\n"
                        f"━━━━━━━━━━━━━━━━━━━━━\n"
                        f"🌐 <b>Target:</b> <code>{html.escape(url)}</code>\n"
                        f"✅ <b>Format: .{format_output.upper()}</b>\n"
                        f"👍 <b>Download complete.</b></blockquote>",
                parse_mode=ParseMode.HTML,
            )

        os.remove(output_file_name)
        await status_msg.delete()

    except Exception as e:
        await status_msg.edit_text(
            f"<blockquote>❌ <b>SavageCode — Error:</b>\n"
            f"Unable to download the source code.\n"
            f"<code>{html.escape(str(e))}</code></blockquote>",
            parse_mode=ParseMode.HTML,
        )


source_handler = CommandHandler("source", get_source_code)
