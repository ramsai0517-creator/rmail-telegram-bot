
import os
import sqlite3
import secrets
import string

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
DOMAIN = "rmail.aclclouds.online"
DB_NAME = "rmail.db"


def setup_database():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            address TEXT UNIQUE NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def generate_address():
    chars = string.ascii_lowercase + string.digits
    while True:
        alias = ''.join(secrets.choice(chars) for _ in range(12))
        address = f"{alias}@{DOMAIN}"

        conn = sqlite3.connect(DB_NAME)
        exists = conn.execute(
            "SELECT 1 FROM emails WHERE address = ?",
            (address,)
        ).fetchone()
        conn.close()

        if not exists:
            return address


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to RMail!\n\n"
        "/create - Create an email address\n"
        "/myemails - View your addresses\n"
        "/delete - Delete your latest address\n"
        "/help - Help"
    )


async def create_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    address = generate_address()
    user_id = update.effective_user.id

    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "INSERT INTO emails (user_id, address) VALUES (?, ?)",
        (user_id, address)
    )
    conn.commit()
    conn.close()

    await update.message.reply_text(
        f"Your RMail address:\n\n{address}\n\n"
        "Address saved in RMail."
    )


async def myemails(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    conn = sqlite3.connect(DB_NAME)
    rows = conn.execute(
        "SELECT address FROM emails WHERE user_id = ?",
        (user_id,)
    ).fetchall()
    conn.close()

    if not rows:
        await update.message.reply_text("You have no email addresses. Use /create")
        return

    result = "\n".join(row[0] for row in rows)
    await update.message.reply_text("Your RMail addresses:\n\n" + result)


async def delete_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    conn = sqlite3.connect(DB_NAME)
    row = conn.execute(
        "SELECT id, address FROM emails WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,)
    ).fetchone()

    if row:
        conn.execute("DELETE FROM emails WHERE id = ?", (row[0],))
        conn.commit()

    conn.close()

    if row:
        await update.message.reply_text(f"Deleted: {row[1]}")
    else:
        await update.message.reply_text("You have no addresses to delete.")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/create - Create an address\n"
        "/myemails - View saved addresses\n"
        "/delete - Delete latest address"
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing.")

    setup_database()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("create", create_email))
    app.add_handler(CommandHandler("myemails", myemails))
    app.add_handler(CommandHandler("delete", delete_email))
    app.add_handler(CommandHandler("help", help_command))

    print("RMail bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
