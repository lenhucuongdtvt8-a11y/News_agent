import asyncio
import threading
from src.crawler import NewsCrawler
from src.storage.sqlite_impl import SQLiteStorage
from src.agent import NewsAgent
from src.telegram_handler import TelegramNewsBot
from src.scheduler import NewsScheduler
from src.config_loader import config

async def run_crawler_and_purge():
    storage = SQLiteStorage()
    crawler = NewsCrawler()
    
    while True:
        print("Starting crawl cycle...")
        news = crawler.crawl_all()
        storage.save_to_buffer(news)
        storage.purge_old_data()
        print(f"Crawl complete. Saved {len(news)} items to buffer.")
        # Crawl every 6 hours
        await asyncio.sleep(6 * 3600)

async def post_init(application):
    """Start background tasks after bot initialization"""
    asyncio.create_task(run_crawler_and_purge())
    
    # Setup Scheduler
    bot_handler = TelegramNewsBot()
    scheduler = NewsScheduler(lambda: bot_handler.push_daily_briefing(application.bot))
    scheduler.start()
    print("Background tasks (Crawler & Scheduler) started via post_init.")

def main():
    print("Starting AI News Agent System (Version: Debug-20260317-1115)...")
    bot_handler = TelegramNewsBot()
    application = bot_handler.build_application()
    
    if application:
        # Attach background tasks to the bot's lifecycle
        application.post_init = post_init
        
        # run_polling will manage the event loop, signals, and shutdown
        application.run_polling()

if __name__ == "__main__":
    main()
