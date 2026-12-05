import asyncio
import os
import re
from pyrogram import Client, filters
from pyrogram.types import Message

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
BOT_TOKEN = os.environ["BOT_TOKEN"]

user_client = Client("tg_user_session", api_id=API_ID, api_hash=API_HASH)
bot_client = Client(
    "tg_bot_session", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN
)

PRIVATE_LINK_PATTERN = re.compile(r"https?://t\.me/c/(\d+)/(\d+)")


def parse_private_link(text: str):
  match = PRIVATE_LINK_PATTERN.search(text.strip())
  if not match:
    return None
  return int(f"-100{match.group(1)}"), int(match.group(2))


@bot_client.on_message(filters.command("start"))
async def start_cmd(client: Client, message: Message):
  await message.reply_text(
      "👋 Salom! Yopiq kanal post havolasini yuboring:\n"
      "`https://t.me/c/1234567890/45`"
  )


@bot_client.on_message(filters.private & filters.text)
async def handle_link(client: Client, message: Message):
  parsed = parse_private_link(message.text)
  if not parsed:
    await message.reply_text("⚠️ `https://t.me/c/1234567890/45` ko'rinishida havola yuboring.")
    return

  chat_id, message_id = parsed
  status = await message.reply_text("⏳ Tekshirilmoqda...")
  file_path = None

  try:
    msg = await user_client.get_messages(chat_id, message_id)
    if not msg or msg.empty:
      await status.edit_text("❌ Xabar topilmadi yoki kanalga ruxsat yo'q.")
      return

    if not (msg.photo or msg.video or msg.document):
      await status.edit_text("⚠️ Bu xabarda rasm, video yoki fayl yo'q.")
      return

    await status.edit_text("⬇️ Yuklab olinmoqda...")
    file_path = await msg.download()

    await status.edit_text("⬆️ Yuborilmoqda...")
    caption = msg.caption or ""

    if msg.photo:
      await bot_client.send_photo(message.chat.id, file_path, caption=caption)
    elif msg.video:
      await bot_client.send_video(message.chat.id, file_path, caption=caption)
    else:
      await bot_client.send_document(message.chat.id, file_path, caption=caption)

    await status.edit_text("✅ Tayyor!")

  except Exception as e:
    await status.edit_text(f"❌ Xatolik: {e}")

  finally:
    if file_path and os.path.exists(file_path):
      os.remove(file_path)


async def main():
  await user_client.start()
  await bot_client.start()
  await asyncio.Event().wait()


if __name__ == "__main__":
  asyncio.run(main())