import logging
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from .config_loader import config
from .agent import NewsAgent

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class TelegramNewsBot:
    def __init__(self, agent=None):
        self.token = config.get_env("TELEGRAM_BOT_TOKEN")
        # Support multiple IDs separated by comma
        raw_ids = str(config.get_env("TELEGRAM_CHAT_ID") or "")
        self.chat_ids = [i.strip() for i in raw_ids.split(",") if i.strip()]
        self.agent = agent or NewsAgent()
        self.chunk_size = config.get("telegram.chunk_size", 4000)

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Chào bạn! Tôi là AI News Agent. Tôi sẽ gửi bản tin công nghệ cho bạn vào 17h hàng ngày.\n\n"
            "Các lệnh hỗ trợ:\n"
            "/daily - Nhận bản tin tổng hợp ngay bây giờ\n"
            "/topic <chủ đề> - Tìm kiếm và tổng hợp tin về một chủ đề trong 7 ngày qua"
        )

    async def daily_briefing_manual(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("Đang tổng hợp bản tin hôm nay và gửi cho toàn bộ danh sách, vui lòng đợi giây lát...")
        report = self.agent.process_daily_news()
        
        # Broadcast to all configured users
        for chat_id in self.chat_ids:
            try:
                print(f"Broadcasting manual briefing to {chat_id}...")
                await self.send_long_message(context.bot, chat_id, report)
            except Exception as e:
                print(f"Failed to send to {chat_id}: {e}")
            
        # If the requester's ID isn't in the list, send to them as well
        requester_id = str(update.effective_chat.id)
        if requester_id not in self.chat_ids:
            try:
                await self.send_long_message(context.bot, requester_id, report)
            except Exception as e:
                print(f"Failed to reply to requester {requester_id}: {e}")

    async def handle_topic_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text("Vui lòng nhập chủ đề. Ví dụ: /topic 6G")
            return
            
        topic = " ".join(context.args)
        await update.message.reply_text(f"Đang tìm kiếm và tổng hợp tin tức về '{topic}' trong 7 ngày qua...")
        result = self.agent.search_and_synthesize(topic)
        await self.send_long_message(context.bot, update.effective_chat.id, result)

    async def send_long_message(self, bot, chat_id, text):
        """Split message on newlines to avoid cutting HTML tags in the middle."""
        if len(text) <= self.chunk_size:
            await bot.send_message(chat_id=chat_id, text=text, parse_mode='HTML')
            return

        lines = text.split('\n')
        chunks = []
        current = []
        current_len = 0

        for line in lines:
            # +1 for the newline character we'll add back
            line_len = len(line) + 1
            if current_len + line_len > self.chunk_size and current:
                chunks.append('\n'.join(current))
                current = []
                current_len = 0
            current.append(line)
            current_len += line_len

        if current:
            chunks.append('\n'.join(current))

        for i, chunk in enumerate(chunks):
            await bot.send_message(
                chat_id=chat_id,
                text=f"(Phần {i+1}/{len(chunks)})\n{chunk}",
                parse_mode='HTML'
            )

    async def push_daily_briefing(self, bot):
        """Method to be called by the scheduler"""
        if not self.chat_ids:
            print("Error: TELEGRAM_CHAT_ID not set.")
            return
            
        report = self.agent.process_daily_news()
        for chat_id in self.chat_ids:
            try:
                print(f"Pushing daily briefing to {chat_id}...")
                await self.send_long_message(bot, chat_id, report)
            except Exception as e:
                print(f"Failed to push to {chat_id}: {e}")

    def build_application(self):
        if not self.token:
            print("Error: TELEGRAM_BOT_TOKEN not set.")
            return None
            
        application = ApplicationBuilder().token(self.token).build()
        
        application.add_handler(CommandHandler('start', self.start))
        application.add_handler(CommandHandler('daily', self.daily_briefing_manual))
        application.add_handler(CommandHandler('topic', self.handle_topic_query))
        
        return application

    def run(self):
        application = self.build_application()
        if application:
            print("Telegram Bot is starting...")
            application.run_polling()
