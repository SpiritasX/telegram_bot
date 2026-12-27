from telegram import Update
from telegram.ext import ContextTypes
import logging
from app.services.user_service import UserService
from app.utils.decorators import student_required

logger = logging.getLogger(__name__)

class BaseHandlers:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    @student_required
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.info(
            "Bot started by: %s (%s) %s %s",
            update.effective_user.id,
            update.effective_user.username,
            update.effective_user.first_name,
            update.effective_user.last_name
        )
        user_id = update.effective_user.id

        commands = [
            "/start - Prikaži ovu poruku",
            "/register - Registruj se",
        ]

        if self.user_service.is_student(user_id):
            commands.extend([
                "/addtopic - Predloži novu temu",
                "/leaderboard - Prikaži rang listu tema i glasaj",
                "/topicinfo <naslov> - Prikaži detalje o temi",
            ])

        if self.user_service.is_admin(user_id):
            commands.extend([
                "/addstudent <index> <kod> - Autorizuj studenta",
                "/removestudent <index> - Ukloni studenta",
            ])
            
        if self.user_service.is_superadmin(user_id):
            commands.extend([
                "/addadmin <user_id> - Unapredi u administratora",
                "/removeuser <user_id> - Ukloni korisnika",
                "/cleartopics - Obriši sve teme i glasove",
            ])

        message = "Dobrodošli! Dostupne komande:\n" + "\n".join(commands)
        await update.message.reply_text(message)

    async def register(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        result = self.user_service.generate_registration_code(user_id)
        await update.message.reply_text(result)
