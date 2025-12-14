import asyncio
import re
import os

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.messages import GetHistoryRequest

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ========== ENV VARIABLES ==========
API_ID = int(os.getenv("35062884"))
API_HASH = os.getenv("6e733258e9ccb8a0c2b06765d966236a")
SESSION_STRING = os.getenv("BQIXBGQABMXx4r8lUmEC6Nbn6ef63HrhlNpitp3YKE8vosfAYpPifo1L3AlLw2GMyoFtFXa1oIFRt1P6Zj-AGyHRx9zcQV8IqZHhXffNMIPve05MPggDxg907qMelmXOrO1heoJIvSlojcZ46Y0gRHI8-utAT43cEUWREHrxRutmCQRhYs8IkvwXeW5HLEz4DZavjVP--N1ozrvMHUWc31C_kpu_RcqIiOMnJLX0pgQJ7yNGFtNNU4Ph72LOsefbEgC16-jRxYjvATnaZ2CKcKy6aHhmMDFI4izcn518NbH_0JinClM_HPfw66jk7DaRxr7Pek8u9cDh0r0_PB2_xhNRkiEy5wAAAAHA9vYtAA")
BOT_TOKEN = os.getenv("8400559866:AAGU48t-KDPJyu0kmWxjVi-fryc2LTtYZ48")

# ========== TELETHON CLIENT ==========
tele_client = TelegramClient(
    StringSession(SESSION_STRING),
    API_ID,
    API_HASH
)

# ========== PATTERN (EDIT WHAT YOU WANT TO EXTRACT) ==========
PATTERN = re.compile(r".+")  # <- replace with your own rule

# ========== BOT COMMANDS ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ Scraper Bot Ready\n\n"
        "Command:\n"
        "/scrap @channel_username"
    )

async def scrap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Usage: /scrap @channel")
        return

    channel = context.args[0].replace("@", "")
    chat_id = update.message.chat_id

    await update.message.reply_text(f"🔍 Scraping started for @{channel}")

    await tele_client.start()

    try:
        entity = await tele_client.get_entity(channel)
    except Exception:
        await update.message.reply_text("❌ Channel not found or private")
        return

    offset_id = 0
    limit = 100
    found = 0

    while True:
        history = await tele_client(GetHistoryRequest(
            peer=entity,
            offset_id=offset_id,
            offset_date=None,
            add_offset=0,
            limit=limit,
            max_id=0,
            min_id=0,
            hash=0
        ))

        if not history.messages:
            break

        for msg in history.messages:
            if msg.message:
                matches = PATTERN.findall(msg.message)
                for m in matches:
                    found += 1
                    await context.bot.send_message(chat_id, m)

        offset_id = history.messages[-1].id
        await asyncio.sleep(1)  # anti-flood

    await update.message.reply_text(f"✅ Done. Found: {found}")

# ========== MAIN ==========
async def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("scrap", scrap))
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())