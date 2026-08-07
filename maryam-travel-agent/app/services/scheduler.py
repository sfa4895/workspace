import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import get_settings
from app.db import async_session
from app.services.reporting import AnalyticsEngine
from app.services.notifier import TelegramNotifier

logger = logging.getLogger(__name__)

DAY_MAP = {
    "mon": "mon",
    "tue": "tue",
    "wed": "wed",
    "thu": "thu",
    "fri": "fri",
    "sat": "sat",
    "sun": "sun",
}


class ReportScheduler:
    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.engine = AnalyticsEngine()
        self.notifier = TelegramNotifier()
        self.scheduler = AsyncIOScheduler()

    async def send_daily_report(self) -> None:
        logger.info("Kunlik hisobot yaratilmoqda...")
        async with async_session() as session:
            report = await self.engine.generate_report(session, "daily", days=1)
            await session.commit()
        await self.notifier.send_report("daily", report.summary)
        logger.info("Kunlik hisobot yuborildi")

    async def send_weekly_report(self) -> None:
        logger.info("Haftalik hisobot yaratilmoqda...")
        async with async_session() as session:
            report = await self.engine.generate_report(session, "weekly", days=7)
            await session.commit()
        await self.notifier.send_report("weekly", report.summary)
        logger.info("Haftalik hisobot yuborildi")

    def start(self) -> None:
        self.scheduler.add_job(
            self.send_daily_report,
            CronTrigger(hour=self.settings.daily_report_hour, minute=0),
            id="daily_report",
            replace_existing=True,
        )

        weekly_day = DAY_MAP.get(self.settings.weekly_report_day.lower(), "mon")
        self.scheduler.add_job(
            self.send_weekly_report,
            CronTrigger(
                day_of_week=weekly_day,
                hour=self.settings.weekly_report_hour,
                minute=0,
            ),
            id="weekly_report",
            replace_existing=True,
        )

        self.scheduler.start()
        logger.info("Hisobot rejalashtiruvchi ishga tushdi")

    def stop(self) -> None:
        self.scheduler.shutdown(wait=False)
