from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ConversationHandler, MessageHandler, filters
import uuid
import logging

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
# set higher logging level for httpx to avoid logging all GET and POST requests
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

from app.config.settings import BOT_TOKEN, SUPERADMIN_ID
from app.database.init_db import init_db
from app.repositories.user_repository import UserRepository
from app.repositories.topic_repository import TopicRepository
from app.services.user_service import UserService
from app.services.topic_service import TopicService
from app.bot.base_handlers import BaseHandlers
from app.bot.user_handlers import UserHandlers
from app.bot.topic_handlers import TopicHandlers, TITLE, DESCRIPTION, SOURCES
from app.model.User import User
from app.model.Role import Role

def setup_database():
    init_db()
    # Ensure superadmin exists
    user_repo = UserRepository()
    if not user_repo.get_by_telegram_id(SUPERADMIN_ID):
        superadmin = User(
            id=str(uuid.uuid4()),
            telegram_id=SUPERADMIN_ID,
            role=Role.SUPERADMIN,
            username="superadmin"
        )
        user_repo.save(superadmin)

def main():
    setup_database()

    user_repo = UserRepository()
    topic_repo = TopicRepository()
    user_service = UserService(user_repo)
    topic_service = TopicService(topic_repo)
    
    base_handlers = BaseHandlers(user_service)
    user_handlers = UserHandlers(user_service)
    topic_handlers = TopicHandlers(user_service, topic_service)

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", base_handlers.start))
    app.add_handler(CommandHandler("register", base_handlers.register))
    app.add_handler(CommandHandler("addadmin", user_handlers.add_admin))
    app.add_handler(CommandHandler("addstudent", user_handlers.add_student))
    app.add_handler(CommandHandler("removestudent", user_handlers.remove_student))
    app.add_handler(CommandHandler("removeuser", user_handlers.remove_user))
    add_topic_conv = ConversationHandler(
        entry_points=[CommandHandler("addtopic", topic_handlers.add_topic)],
        states={
            TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, topic_handlers.receive_title)],
            DESCRIPTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, topic_handlers.receive_description),
                CommandHandler("skip", topic_handlers.receive_description)
            ],
            SOURCES: [
                MessageHandler((filters.TEXT | filters.Document.ALL) & ~filters.COMMAND, topic_handlers.receive_source),
                CommandHandler("done", topic_handlers.done_add_topic)
            ],
        },
        fallbacks=[CommandHandler("cancel", topic_handlers.cancel)],
    )
    app.add_handler(add_topic_conv)

    app.add_handler(CommandHandler("leaderboard", topic_handlers.leaderboard))
    app.add_handler(CommandHandler("topicinfo", topic_handlers.topic_info))
    app.add_handler(CommandHandler("cleartopics", topic_handlers.clear_topics))
    app.add_handler(CallbackQueryHandler(topic_handlers.button_click))

    logger.info("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
