import asyncio
import random
from colorama import init
from telegram import Update
from credentials import CredentialManager
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes



AUTH_WORDS = ['banana']

class TheBot:
    def __init__(self):
        self.token = None
        self.chatid = None
        self.bot_watchword = None
        self.authenticated = asyncio.Event()
        self.creds = CredentialManager()

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message and update.message.text == self.bot_watchword:
            self.chatid = update.message.chat_id
            print(f"\n[+] Success! Received Chat ID: {self.chatid}")
            if self.creds.is_set("telegram_chatid"):
                self.creds.change("telegram_chatid", self.chatid)
            else:
                self.creds.add("telegram_chatid", self.chatid)

            if self.creds.is_set("telegram_token"):
                self.creds.change("telegram_token", self.token)
            else:
                self.creds.add("telegram_token", self.token)
            self.creds.sync()
            self.authenticated.set()

    async def run(self):
        self.token = input("Enter your telegram bot's token: ").strip()
        
        self.bot_watchword = random.choice(AUTH_WORDS)

        app = ApplicationBuilder().token(self.token).build()
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

        await app.initialize()
        
        # Fetch and display the bot username using get_me()
        bot_info = await app.bot.get_me()
        def link(url, text):
            esc = "\033"
            return f"{esc}]8;;{url}{esc}\\{text}{esc}]8;;{esc}\\"

        url = f"https://t.me/{bot_info.username}"
        init(autoreset=True)
        print(f"Send this exact string to fetch your chat id: {self.bot_watchword} to {link(url, '@' + bot_info.username)}")

        await app.updater.start_polling()
        await app.start()

        try:
            await asyncio.wait_for(self.authenticated.wait(), timeout=60.0)
            print("Credentials saved successfully.")
        except asyncio.TimeoutError:
            print("\n[!] Timeout: Chat ID not received.")
        finally:
            await app.updater.stop()
            await app.stop()
            await app.shutdown()

if __name__ == "__main__":
    bot = TheBot()
    asyncio.run(bot.run())
