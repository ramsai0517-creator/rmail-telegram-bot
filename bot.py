import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to RMail Bot!\n\n"
        "/create - Create email\n"
        "/myemails - View your emails\n"
        "/help - Help"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "RMail Bot\n"
        "Generate and manage your email addresses."
    )

async def create(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Email creation will be connected after configuring your email provider."
    )

async def myemails(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Your saved email addresses will appear here."
    )

def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN environment variable is missing")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("create", create))
    app.add_handler(CommandHandler("myemails", myemails))

    app.run_polling()

if __name__ == "__main__":
    main()
