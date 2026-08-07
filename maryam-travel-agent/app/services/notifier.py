import logging

from telegram import Bot
from telegram.constants import ParseMode
from telegram.error import TelegramError

from app.config import get_settings

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Maryam Travel jamoasiga postlar va ogohlantirishlarni yuboradi."""

    def __init__(self) -> None:
        settings = get_settings()
        self.bot = Bot(token=settings.telegram_bot_token)
        self.chat_id = settings.telegram_alert_chat_id

    async def send_message(self, text: str, parse_mode: str | None = ParseMode.HTML) -> bool:
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=text[:4096],
                parse_mode=parse_mode,
                disable_web_page_preview=False,
            )
            return True
        except TelegramError:
            logger.exception("Xabar yuborishda xatolik")
            return False

    async def forward_new_post(
        self,
        channel_username: str,
        message_id: int,
        text: str,
        post_url: str | None = None,
    ) -> bool:
        header = f"📢 <b>Yangi post</b> — {channel_username}\n"
        if post_url:
            header += f'🔗 <a href="{post_url}">Postga o\'tish</a>\n'
        header += "─" * 30 + "\n\n"

        body = text or "(Media post — matn yo'q)"
        message = header + body

        return await self.send_message(message)

    async def send_alert(self, title: str, message: str) -> bool:
        text = f"⚠️ <b>{title}</b>\n\n{message}"
        return await self.send_message(text)

    async def send_report(self, report_type: str, summary: str) -> bool:
        emoji = "📅" if report_type == "daily" else "📊"
        label = "Kunlik" if report_type == "daily" else "Haftalik"
        text = f"{emoji} <b>{label} tahlil hisoboti</b>\n\n{summary}"
        return await self.send_message(text)
