import logging
from datetime import datetime, timezone

from sqlalchemy import select
from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaDocument, MessageMediaPhoto

from app.config import get_settings
from app.db import async_session
from app.models.database import AlertLog, ChannelPost, CompetitorChannel, PostStatus
from app.services.analytics import PostProcessor
from app.services.notifier import TelegramNotifier

logger = logging.getLogger(__name__)


class TelegramMonitor:
    """Raqobatchi Telegram kanallarini kuzatadi."""

    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.client = TelegramClient(
            settings.telegram_session_name,
            settings.telegram_api_id,
            settings.telegram_api_hash,
        )
        self.processor = PostProcessor()
        self.notifier = TelegramNotifier()
        self._running = False

    async def ensure_channels(self) -> None:
        async with async_session() as session:
            for username in self.settings.channel_list:
                clean = username.lstrip("@")
                existing = await session.execute(
                    select(CompetitorChannel).where(CompetitorChannel.username == clean)
                )
                if not existing.scalar_one_or_none():
                    session.add(CompetitorChannel(username=clean, is_active=True))
            await session.commit()

    async def sync_historical(self, limit: int = 50) -> int:
        """Kanallarning oxirgi postlarini birinchi marta yuklash."""
        count = 0
        async with self.client:
            async with async_session() as session:
                channels = await session.execute(
                    select(CompetitorChannel).where(CompetitorChannel.is_active.is_(True))
                )
                for channel in channels.scalars():
                    try:
                        entity = await self.client.get_entity(channel.username)
                        channel.title = getattr(entity, "title", channel.username)

                        async for message in self.client.iter_messages(entity, limit=limit):
                            saved = await self._save_message(session, channel, message)
                            if saved:
                                count += 1
                        await session.commit()
                    except Exception:
                        logger.exception("Kanal sinxronlashda xatolik: %s", channel.username)
        return count

    async def _save_message(self, session, channel: CompetitorChannel, message) -> bool:
        existing = await session.execute(
            select(ChannelPost).where(
                ChannelPost.channel_id == channel.id,
                ChannelPost.message_id == message.id,
            )
        )
        if existing.scalar_one_or_none():
            return False

        text = message.text or message.message or ""
        media_type = None
        if message.media:
            if isinstance(message.media, MessageMediaPhoto):
                media_type = "photo"
            elif isinstance(message.media, MessageMediaDocument):
                media_type = "document"

        post_url = f"https://t.me/{channel.username}/{message.id}"
        posted_at = message.date
        if posted_at and posted_at.tzinfo is None:
            posted_at = posted_at.replace(tzinfo=timezone.utc)

        post = ChannelPost(
            channel_id=channel.id,
            message_id=message.id,
            text=text,
            raw_text=text,
            media_type=media_type,
            post_url=post_url,
            posted_at=posted_at,
            status=PostStatus.NEW.value,
        )
        session.add(post)
        await session.flush()

        if message.id and (not channel.last_message_id or message.id > channel.last_message_id):
            channel.last_message_id = message.id

        return True

    async def process_pending_posts(self) -> int:
        """Yangi postlarni qayta ishlash: yuborish + AI tahlil."""
        processed = 0
        async with async_session() as session:
            result = await session.execute(
                select(ChannelPost, CompetitorChannel)
                .join(CompetitorChannel)
                .where(ChannelPost.status == PostStatus.NEW.value)
                .order_by(ChannelPost.created_at)
                .limit(20)
            )

            for post, channel in result:
                if not post.forwarded:
                    await self.notifier.forward_new_post(
                        channel_username=f"@{channel.username}",
                        message_id=post.message_id,
                        text=post.text or "",
                        post_url=post.post_url,
                    )
                    post.forwarded = True

                try:
                    await self.processor.process_post(session, post.id)
                    processed += 1
                except Exception:
                    logger.exception("Post qayta ishlashda xatolik: %s", post.id)
                    post.status = PostStatus.FAILED.value

            await self._send_pending_alerts(session)
            await session.commit()

        return processed

    async def _send_pending_alerts(self, session) -> None:
        result = await session.execute(
            select(AlertLog).where(AlertLog.sent.is_(False)).limit(20)
        )
        for alert in result.scalars():
            success = await self.notifier.send_alert(alert.title, alert.message)
            if success:
                alert.sent = True

    async def poll_new_messages(self) -> int:
        """Yangi xabarlarni tekshirish (polling rejimi)."""
        new_count = 0
        async with self.client:
            async with async_session() as session:
                channels = await session.execute(
                    select(CompetitorChannel).where(CompetitorChannel.is_active.is_(True))
                )
                for channel in channels.scalars():
                    try:
                        entity = await self.client.get_entity(channel.username)
                        min_id = channel.last_message_id or 0

                        async for message in self.client.iter_messages(
                            entity, min_id=min_id, limit=100
                        ):
                            if message.id <= min_id:
                                continue
                            saved = await self._save_message(session, channel, message)
                            if saved:
                                new_count += 1
                    except Exception:
                        logger.exception("Polling xatosi: %s", channel.username)

                await session.commit()

        if new_count:
            await self.process_pending_posts()

        return new_count

    def setup_event_handlers(self) -> None:
        """Real-time monitoring uchun event handler."""

        @self.client.on(events.NewMessage())
        async def on_new_message(event):
            chat = await event.get_chat()
            username = getattr(chat, "username", None)
            if not username:
                return

            async with async_session() as session:
                result = await session.execute(
                    select(CompetitorChannel).where(
                        CompetitorChannel.username == username,
                        CompetitorChannel.is_active.is_(True),
                    )
                )
                channel = result.scalar_one_or_none()
                if not channel:
                    return

                saved = await self._save_message(session, channel, event.message)
                await session.commit()

            if saved:
                await self.process_pending_posts()

    async def start_realtime(self) -> None:
        await self.ensure_channels()
        self.setup_event_handlers()
        async with self.client:
            self._running = True
            logger.info("Real-time monitoring boshlandi")
            await self.client.run_until_disconnected()

    async def start_polling_loop(self) -> None:
        import asyncio

        await self.ensure_channels()
        logger.info(
            "Polling monitoring boshlandi (interval: %ds)",
            self.settings.poll_interval_seconds,
        )
        while True:
            try:
                new = await self.poll_new_messages()
                if new:
                    logger.info("%d ta yangi post topildi", new)
                else:
                    await self.process_pending_posts()
            except Exception:
                logger.exception("Polling tsikli xatosi")
            await asyncio.sleep(self.settings.poll_interval_seconds)
