from telegram import Update
from telegram.ext import ContextTypes
import logging
from app.services.user_service import UserService
from app.utils.decorators import admin_required, superadmin_required
from app.config.messages import (
    USAGE_ADDADMIN, USAGE_ADDSTUDENT, USAGE_REMOVEUSER, USAGE_REMOVESTUDENT, INVALID_USER_ID
)

logger = logging.getLogger(__name__)

class UserHandlers:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    @superadmin_required
    async def add_admin(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not context.args:
            await update.message.reply_text(USAGE_ADDADMIN)
            return
        try:
            new_admin_id = int(context.args[0])
            result = self.user_service.add_admin(user_id, new_admin_id)
            await update.message.reply_text(result)
        except ValueError:
            await update.message.reply_text(INVALID_USER_ID)

    @admin_required
    async def add_student(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(USAGE_ADDSTUDENT)
            return
        
        try:
            # Last argument is the code, everything before is the index
            code = context.args[-1]
            student_id = " ".join(context.args[:-1])
            
            result = self.user_service.add_student(user_id, student_id, code)
            await update.message.reply_text(result)
        except Exception as e:
            logger.error(f"Error adding student: {e}")
            await update.message.reply_text("Došlo je do greške prilikom dodavanja studenta.")

    @admin_required
    async def remove_student(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(USAGE_REMOVESTUDENT)
            return
        
        student_id = " ".join(context.args)
        result = self.user_service.remove_student_by_id(student_id)
        await update.message.reply_text(result)

    @superadmin_required
    async def remove_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(USAGE_REMOVEUSER)
            return
        try:
            target_id = int(context.args[0])
            result = self.user_service.remove_user(target_id)
            await update.message.reply_text(result)
        except ValueError:
            await update.message.reply_text(INVALID_USER_ID)
