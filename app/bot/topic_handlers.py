from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters
import logging
from app.services.user_service import UserService
from app.services.topic_service import TopicService, MAX_TOPICS_PER_USER
from app.utils.decorators import student_required, superadmin_required
from app.utils.formatters import format_topic_info
from app.config.messages import (
    PROMPT_TITLE, PROMPT_DESCRIPTION, PROMPT_SOURCES, 
    SOURCE_ADDED_URL, SOURCE_ADDED_DOC, INVALID_URL, INVALID_SOURCE,
    TOPIC_CANCELLED, NO_TOPICS, TOPICS_CLEARED, DOC_SENDING, DOC_NOT_FOUND,
    USAGE_TOPICINFO, LIMIT_REACHED, UNAUTHORIZED
)

logger = logging.getLogger(__name__)

# States
TITLE, DESCRIPTION, SOURCES = range(3)

class TopicHandlers:
    def __init__(self, user_service: UserService, topic_service: TopicService):
        self.user_service = user_service
        self.topic_service = topic_service

    @student_required
    async def add_topic(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id

        if self.topic_service.repo.count_by_author(user_id) >= MAX_TOPICS_PER_USER:
            await update.message.reply_text(LIMIT_REACHED)
            return ConversationHandler.END
        
        await update.message.reply_text(PROMPT_TITLE)
        return TITLE

    async def receive_title(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        title = update.message.text
        if self.topic_service.repo.exists(title):
            await update.message.reply_text(f"{TOPIC_EXISTS} Unesite drugi naslov ili /cancel:")
            return TITLE
        
        context.user_data['new_topic'] = {'title': title, 'sources': []}
        await update.message.reply_text(PROMPT_DESCRIPTION)
        return DESCRIPTION

    async def receive_description(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        description = update.message.text
        # TODO doesn't get skipped if description has extra characters?
        if description == '/skip':
            description = None
        
        context.user_data['new_topic']['description'] = description
        await update.message.reply_text(PROMPT_SOURCES)
        return SOURCES

    async def receive_source(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message.text:
            url = update.message.text
            if url.startswith('http'):
                context.user_data['new_topic']['sources'].append({
                    'type': 'url',
                    'content': url,
                    'name': None
                })
                await update.message.reply_text(SOURCE_ADDED_URL)
            else:
                await update.message.reply_text(INVALID_URL)
        elif update.message.document:
            doc = update.message.document
            context.user_data['new_topic']['sources'].append({
                'type': 'document',
                'content': doc.file_id,
                'name': doc.file_name
            })
            await update.message.reply_text(SOURCE_ADDED_DOC.format(name=doc.file_name))
        else:
            await update.message.reply_text(INVALID_SOURCE)
        
        return SOURCES

    async def done_add_topic(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        data = context.user_data.get('new_topic')
        if not data:
            return ConversationHandler.END
        
        user_id = update.effective_user.id
        result = self.topic_service.add_topic_full(
            user_id, 
            data['title'], 
            data['description'], 
            data['sources']
        )
        
        await update.message.reply_text(result)
        context.user_data.pop('new_topic', None)
        return ConversationHandler.END

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(TOPIC_CANCELLED)
        context.user_data.pop('new_topic', None)
        return ConversationHandler.END

    @student_required
    async def leaderboard(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await self._show_leaderboard(update, context)

    async def _show_leaderboard(self, update: Update, context: ContextTypes.DEFAULT_TYPE, query=None):
        user_id = (update.effective_user.id if update.effective_user else query.from_user.id)
        leaderboard = self.topic_service.get_leaderboard()
        
        if not leaderboard:
            text = NO_TOPICS
            if query:
                await query.edit_message_text(text)
            else:
                await update.message.reply_text(text)
            return
        
        message = "<b>Rang lista tema:</b>\n\n"
        keyboard = []
        for i, item in enumerate(leaderboard, 1):
            title = item["title"]
            votes = item["votes"]
            voted = user_id in item["voters"]
            
            message += f"{i}. {title} - {votes} glasova\n"

            vote_icon = "✅" if voted else "◻️"
            keyboard.append([
                InlineKeyboardButton(f"{vote_icon} Glasaj", callback_data=f"vote_{title}"),
                InlineKeyboardButton("ℹ️ Info", callback_data=f"info_{title}")
            ])
            
        reply_markup = InlineKeyboardMarkup(keyboard)
        if query:
            await query.edit_message_text(message, reply_markup=reply_markup, parse_mode='HTML')
        else:
            await update.message.reply_text(message, reply_markup=reply_markup, parse_mode='HTML')

    @student_required
    async def button_click(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        user_id = query.from_user.id
        
        data = query.data
        if data.startswith("vote_"):
            title = data[5:]
            result = self.topic_service.toggle_vote(user_id, title)
            if result:
                await query.answer(result)
            await self._show_leaderboard(update, context, query=query)
            
        elif data.startswith("info_"):
            title = data[5:]
            await self._show_topic_info(query, title)

        elif data.startswith("getdoc_"):
            source_id = data[7:]
            source = self.topic_service.get_source(source_id)
            if source and source['type'] == 'document':
                await query.answer(DOC_SENDING)
                await context.bot.send_document(
                    chat_id=query.message.chat_id,
                    document=source['content']
                )
            else:
                await query.answer(DOC_NOT_FOUND, show_alert=True)
            
        elif data == "back_to_list":
            await self._show_leaderboard(update, context, query=query)

    @student_required
    async def topic_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        title = " ".join(context.args)
        if not title:
            await update.message.reply_text(USAGE_TOPICINFO)
            return
            
        details = self.topic_service.get_topic_details(title)
        if not details:
            await update.message.reply_text("Tema nije pronađena.")
            return
            
        message = format_topic_info(details)
        reply_markup = self._get_topic_info_keyboard(details)
        await update.message.reply_text(message, reply_markup=reply_markup, parse_mode='HTML', disable_web_page_preview=True)

    async def _show_topic_info(self, query, title: str):
        details = self.topic_service.get_topic_details(title)
        if not details:
            await query.answer("Tema nije pronađena.")
            return

        message = format_topic_info(details)
        reply_markup = self._get_topic_info_keyboard(details)
        await query.edit_message_text(message, reply_markup=reply_markup, parse_mode='HTML', disable_web_page_preview=True)

    def _get_topic_info_keyboard(self, details: dict) -> InlineKeyboardMarkup:
        keyboard = []
        if details['sources']:
            for s in details['sources']:
                if s['type'] == 'document':
                    keyboard.append([InlineKeyboardButton(f"📥 {s['name'] or 'Prilog'}", callback_data=f"getdoc_{s['id']}")])
        keyboard.append([InlineKeyboardButton("⬅️ Nazad", callback_data="back_to_list")])
        return InlineKeyboardMarkup(keyboard)

    @superadmin_required
    async def clear_topics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        self.topic_service.clear()
        await update.message.reply_text(TOPICS_CLEARED)
