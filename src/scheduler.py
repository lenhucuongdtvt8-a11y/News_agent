from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from .config_loader import config
import asyncio

class NewsScheduler:
    def __init__(self, bot_callback):
        self.scheduler = AsyncIOScheduler()
        self.bot_callback = bot_callback
        self.time_str = config.get("scheduler.daily_briefing_time", "17:00")
        self.timezone = config.get("scheduler.timezone", "Asia/Ho_Chi_Minh")

    def start(self):
        hour, minute = self.time_str.split(':')
        self.scheduler.add_job(
            self.bot_callback,
            CronTrigger(hour=hour, minute=minute, timezone=self.timezone),
            name="Daily Briefing"
        )
        self.scheduler.start()
        print(f"Scheduler started. Daily briefing set for {self.time_str} ({self.timezone})")

    def run_until_interrupted(self):
        self.start()
        try:
            asyncio.get_event_loop().run_forever()
        except (KeyboardInterrupt, SystemExit):
            pass
