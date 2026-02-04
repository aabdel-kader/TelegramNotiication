from telegram import Bot
import asyncio

async def main():
    bot = Bot(token="8523868725:AAFCl5RCAGlNX68r0SBtsD1skVLNam6KbiE")
    updates = await bot.get_updates(limit=5)

    print("\nآخر الرسائل التي وصلت للبوت:\n")
    for update in updates:
        if update.message:
            print("Text:", update.message.text)
            print("CHAT ID:", update.message.chat.id)
            print("-" * 40)

asyncio.run(main())
