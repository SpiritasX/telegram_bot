from functools import wraps
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from app.config.messages import STUDENT_REQUIRED, ADMIN_REQUIRED, SUPERADMIN_REQUIRED, UNAUTHORIZED

def student_required(func):
    @wraps(func)
    async def wrapper(self, update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        if not self.user_service.is_student(user_id):
            if update.callback_query:
                await update.callback_query.answer(UNAUTHORIZED, show_alert=True)
            elif update.message:
                await update.message.reply_text(STUDENT_REQUIRED)
            return ConversationHandler.END
        return await func(self, update, context, *args, **kwargs)
    return wrapper

def admin_required(func):
    @wraps(func)
    async def wrapper(self, update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        if not self.user_service.is_admin(user_id):
            if update.callback_query:
                await update.callback_query.answer(ADMIN_REQUIRED, show_alert=True)
            elif update.message:
                await update.message.reply_text(ADMIN_REQUIRED)
            return ConversationHandler.END
        return await func(self, update, context, *args, **kwargs)
    return wrapper

def superadmin_required(func):
    @wraps(func)
    async def wrapper(self, update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        if not self.user_service.is_superadmin(user_id):
            if update.callback_query:
                await update.callback_query.answer(SUPERADMIN_REQUIRED, show_alert=True)
            elif update.message:
                await update.message.reply_text(SUPERADMIN_REQUIRED)
            return ConversationHandler.END
        return await func(self, update, context, *args, **kwargs)
    return wrapper
