import asyncio
import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from app.config import get_settings
from app.db import async_session
from app.services.channel_manager import ChannelManager, parse_usernames

logger = logging.getLogger(__name__)

HELP_TEXT = """🤖 <b>Maryam Travel — Raqobatchilar agenti</b>

<b>Kanal boshqaruvi:</b>
/kanallar — kuzatilayotgan kanallar ro'yxati
/qoshish @kanal — yangi kanal qo'shish
/qoshish @kanal1 @kanal2 — bir nechta kanal qo'shish
/ochirish @kanal — kanalni o'chirish

<b>Misol:</b>
<code>/qoshish @competitor_travel</code>
<code>/ochirish @competitor_travel</code>

Kanal nomini @ bilan yoki linksiz ham yozish mumkin.
Masalan: <code>/qoshish competitor_travel</code>"""


class TelegramBotService:
    """Bot orqali raqobatchi kanallar ro'yxatini boshqarish."""

    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.app = (
            Application.builder()
            .token(settings.telegram_bot_token)
            .build()
        )
        self._register_handlers()

    def _register_handlers(self) -> None:
        self.app.add_handler(CommandHandler("start", self.cmd_start))
        self.app.add_handler(CommandHandler("yordam", self.cmd_start))
        self.app.add_handler(CommandHandler("help", self.cmd_start))
        self.app.add_handler(CommandHandler("kanallar", self.cmd_list))
        self.app.add_handler(CommandHandler("list", self.cmd_list))
        self.app.add_handler(CommandHandler("qoshish", self.cmd_add))
        self.app.add_handler(CommandHandler("add", self.cmd_add))
        self.app.add_handler(CommandHandler("ochirish", self.cmd_remove))
        self.app.add_handler(CommandHandler("remove", self.cmd_remove))
        self.app.add_handler(CommandHandler("delete", self.cmd_remove))
        self.app.add_handler(
            MessageHandler(
                filters.TEXT & filters.Regex(r"^@?\w+$") & filters.ChatType.PRIVATE,
                self.handle_quick_add,
            )
        )

    def _is_authorized(self, update: Update) -> bool:
        user = update.effective_user
        chat = update.effective_chat
        if not user or not chat:
            return False

        if chat.id == self.settings.telegram_alert_chat_id:
            return True

        admin_ids = self.settings.admin_id_list
        if admin_ids and user.id in admin_ids:
            return True

        return False

    async def _reply(self, update: Update, text: str) -> None:
        if update.message:
            await update.message.reply_text(text, parse_mode=ParseMode.HTML)

    async def _deny(self, update: Update) -> None:
        await self._reply(
            update,
            "⛔ Sizda bu buyruqni bajarish huquqi yo'q.\n"
            "Faqat adminlar yoki Maryam Travel guruhi a'zolari foydalanishi mumkin.",
        )

    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update):
            await self._deny(update)
            return
        await self._reply(update, HELP_TEXT)

    async def cmd_list(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update):
            await self._deny(update)
            return

        async with async_session() as session:
            channels = await ChannelManager.list_channels(session, active_only=True)
            text = await ChannelManager.format_channel_list(channels)
        await self._reply(update, text)

    async def cmd_add(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update):
            await self._deny(update)
            return

        args_text = " ".join(context.args) if context.args else ""
        usernames = parse_usernames(args_text)

        if not usernames:
            await self._reply(
                update,
                "Kanal nomini kiriting.\n\n<b>Misol:</b>\n<code>/qoshish @competitor_travel</code>",
            )
            return

        async with async_session() as session:
            messages = await ChannelManager.add_channels(session, usernames)
            await session.commit()

        await self._reply(update, "\n".join(messages))

    async def cmd_remove(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update):
            await self._deny(update)
            return

        args_text = " ".join(context.args) if context.args else ""
        usernames = parse_usernames(args_text)

        if not usernames:
            await self._reply(
                update,
                "O'chiriladigan kanal nomini kiriting.\n\n<b>Misol:</b>\n<code>/ochirish @competitor_travel</code>",
            )
            return

        results: list[str] = []
        async with async_session() as session:
            for username in usernames:
                _, msg = await ChannelManager.remove_channel(session, username)
                results.append(msg)
            await session.commit()

        await self._reply(update, "\n".join(results))

    async def handle_quick_add(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Shaxsiy chatda @kanal yuborilsa — avtomatik qo'shish."""
        if not self._is_authorized(update):
            return
        if not update.message or not update.message.text:
            return

        usernames = parse_usernames(update.message.text)
        if not usernames:
            return

        async with async_session() as session:
            messages = await ChannelManager.add_channels(session, usernames)
            await session.commit()

        await self._reply(update, "\n".join(messages))

    async def run_forever(self) -> None:
        """To'xtamaydigan rejim — boshqa servislar bilan parallel."""
        logger.info("Telegram bot ishga tushmoqda (kanal boshqaruvi)...")
        async with self.app:
            await self.app.start()
            await self.app.updater.start_polling(drop_pending_updates=True)
            logger.info("Telegram bot tayyor — /qoshish, /ochirish, /kanallar")
            while True:
                await asyncio.sleep(3600)
