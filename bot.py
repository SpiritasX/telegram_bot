import os
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

DATA_FILES = {
    "admins": "admins.json",
    "students": "students.json",
    "topics": "topics.json"
}

def load_data(file, default):
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return default

def save_data(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

superadmin = int(os.getenv("TELEGRAM_ADMIN_ID"))
admins = load_data(DATA_FILES["admins"], [superadmin])
students = load_data(DATA_FILES["students"], list(admins))
topics = load_data(DATA_FILES["topics"], {})

def is_student(user_id):
    return user_id in students

def is_admin(user_id):
    return user_id in admins

def is_superadmin(user_id):
    return user_id == superadmin

async def add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_superadmin(user_id):
        await update.message.reply_text("You do not have permission to add admins.")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: /addadmin <user_id>")
        return
    
    new_admin = int(context.args[0])
    if new_admin in admins:
        await update.message.reply_text("This user is already an admin.")
    else:
        admins.append(new_admin)
        if new_admin not in students:
            students.append(new_admin)
            save_data(DATA_FILES["students"], students)
        save_data(DATA_FILES["admins"], admins)
        await update.message.reply_text(f"User {new_admin} has been added as an admin.")

async def add_student(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_admin(user_id):
        await update.message.reply_text("You do not have permission to add students.")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: /addstudent <user_id>")
        return
    
    new_student = int(context.args[0])
    if new_student in students:
        await update.message.reply_text("This user is already a student.")
    else:
        students.append(new_student)
        save_data(DATA_FILES["students"], students)
        await update.message.reply_text(f"User {new_student} has been added as a student.")

async def remove_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_superadmin(user_id):
        await update.message.reply_text("You do not have permission to remove users.")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: /removeuser <user_id>")
        return
    
    remove_id = int(context.args[0])
    if remove_id == superadmin:
        await update.message.reply_text("You cannot remove the superadmin!")
        return
    
    if remove_id in admins:
        admins.remove(remove_id)
        save_data(DATA_FILES["admins"], admins)
    if remove_id in students:
        students.remove(remove_id)
        save_data(DATA_FILES["students"], students)
    
    await update.message.reply_text(f"User {remove_id} has been removed.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if not is_student(user_id):
        await update.message.reply_text("Dođi na fakultet i pitaj redare kako da koristiš bota.")
        return

    commands = [
        "/vote - Vote for topics", 
        "/leaderboard - View topic rankings", 
        "/addtopic <topic> - Suggest a new topic"
    ]
    
    if is_admin(user_id):
        commands.append("/addstudent <user_id> - Add a student")
    
    if is_superadmin(user_id):
        commands.extend([
            "/addadmin <user_id> - Add an admin",
            "/removeuser <user_id> - Remove a user",
            "/cleartopics - Clear all topics"
        ])
    
    command_list = "\n".join(commands)
    
    await update.message.reply_text(f"Welcome! Here are your available commands:\n{command_list}")

async def add_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_student(user_id):
        return
    
    if len([t for t in topics if user_id in topics[t]]) >= 2:
        await update.message.reply_text("You can only add up to 2 topics.")
        return
    
    if len(context.args) == 0:
        await update.message.reply_text("Usage: /addtopic <topic>")
        return

    topic = " ".join(context.args)
    if topic in topics:
        await update.message.reply_text("This topic already exists!")
    else:
        topics[topic] = {
            "author": user_id,
            "voters": []
        }
        save_data(DATA_FILES["topics"], topics)
        await update.message.reply_text(f"Topic '{topic}' added!")

async def vote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if not is_student(user_id):
        await update.message.reply_text("Dođi na fakultet i pitaj redare kako da koristiš bota.")
        return
    
    if not topics:
        await update.message.reply_text("No topics available yet!")
        return

    keyboard = [[InlineKeyboardButton(f"{topic} ({len(data["voters"])} votes)", callback_data=topic)] for topic, data in topics.items()]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("Vote for a topic:", reply_markup=reply_markup)

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    topic = query.data

    if topic not in topics:
        await query.answer("Invalid topic!")
        return

    if user_id in topics[topic]["voters"]:
        await query.answer("You have already voted for this topic!")
    else:
        topics[topic]["voters"].append(user_id)
        save_data(DATA_FILES["topics"], topics)
        await query.edit_message_text(text=f"Voted for '{topic}'! ({len(topics[topic]["voters"])} votes)")

async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if not is_student(user_id):
        await update.message.reply_text("Dođi na fakultet i pitaj redare kako da koristiš bota.")
        return
    
    if not topics:
        await update.message.reply_text("No topics have been added yet!")
        return

    sorted_topics = sorted(topics.items(), key=lambda x: len(x[1]["voters"]), reverse=True)
    leaderboard_text = "\n".join([f"{topic}: {len(data["voters"])} votes" for topic, data in sorted_topics])

    await update.message.reply_text(f"📊 **Leaderboard:**\n{leaderboard_text}")

async def clear_topics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_superadmin(user_id):
        return
    topics.clear()
    save_data(DATA_FILES["topics"], topics)

def main():
    application = ApplicationBuilder().token(os.getenv("BOT_TOKEN")).build()

    application.add_handler(CommandHandler("start", start))

    application.add_handler(CommandHandler("addadmin", add_admin))
    application.add_handler(CommandHandler("addstudent", add_student))
    application.add_handler(CommandHandler("removeuser", remove_user))
    application.add_handler(CommandHandler("cleartopics", clear_topics))

    application.add_handler(CommandHandler("addtopic", add_topic))
    application.add_handler(CommandHandler("vote", vote))
    application.add_handler(CommandHandler("leaderboard", leaderboard))
    application.add_handler(CallbackQueryHandler(button_click))

    print("Bot is running...")
    application.run_polling()

if __name__ == "__main__":
    main()
