#!/usr/bin/env python3
"""Maryam Travel — Raqobatchilar tahlili agenti ishga tushirish."""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings
from app.db import init_db
from app.services.scheduler import ReportScheduler
from app.services.telegram_bot import TelegramBotService
from app.services.telegram_monitor import TelegramMonitor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def run_bot() -> None:
    bot = TelegramBotService()
    await bot.run_forever()


async def run_monitor(mode: str = "polling") -> None:
    Path("data").mkdir(exist_ok=True)
    await init_db()

    monitor = TelegramMonitor()
    scheduler = ReportScheduler()
    bot = TelegramBotService()
    scheduler.start()

    if mode == "sync":
        logger.info("Tarixiy postlarni yuklash...")
        count = await monitor.sync_historical(limit=100)
        logger.info("%d ta post yuklandi", count)
        await monitor.process_pending_posts()
        return

    if mode == "realtime":
        await asyncio.gather(monitor.start_realtime(), bot.run_forever())
    else:
        await asyncio.gather(monitor.start_polling_loop(), bot.run_forever())


async def run_api() -> None:
    import uvicorn

    settings = get_settings()
    config = uvicorn.Config(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=False,
    )
    server = uvicorn.Server(config)
    await server.serve()


async def run_all() -> None:
    """API + monitoring bir vaqtda."""
    Path("data").mkdir(exist_ok=True)
    await init_db()

    monitor = TelegramMonitor()
    scheduler = ReportScheduler()
    bot = TelegramBotService()
    scheduler.start()

    await asyncio.gather(
        run_api(),
        monitor.start_polling_loop(),
        bot.run_forever(),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Maryam Travel Competitor Analysis Agent")
    parser.add_argument(
        "command",
        choices=["monitor", "api", "all", "sync"],
        help="monitor: kuzatish | api: dashboard | all: ikkalasi | sync: tarixiy yuklash",
    )
    parser.add_argument(
        "--mode",
        choices=["polling", "realtime"],
        default="polling",
        help="Monitoring rejimi (default: polling)",
    )
    args = parser.parse_args()

    if args.command == "api":
        asyncio.run(run_api())
    elif args.command == "all":
        asyncio.run(run_all())
    elif args.command == "sync":
        asyncio.run(run_monitor("sync"))
    else:
        asyncio.run(run_monitor(args.mode))


if __name__ == "__main__":
    main()
