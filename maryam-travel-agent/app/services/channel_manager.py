import re

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import CompetitorChannel

USERNAME_PATTERN = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]{3,31}$")


def normalize_username(raw: str) -> str:
    username = raw.strip().lstrip("@").lower()
    if username.startswith("https://t.me/"):
        username = username.replace("https://t.me/", "").split("/")[0]
    elif username.startswith("t.me/"):
        username = username.replace("t.me/", "").split("/")[0]
    return username


def parse_usernames(text: str) -> list[str]:
    parts = text.split()
    usernames: list[str] = []
    for part in parts:
        if part.startswith("/"):
            continue
        clean = normalize_username(part)
        if clean and clean not in usernames:
            usernames.append(clean)
    return usernames


class ChannelManager:
    @staticmethod
    async def list_channels(
        session: AsyncSession, active_only: bool = True
    ) -> list[CompetitorChannel]:
        query = select(CompetitorChannel).order_by(CompetitorChannel.username)
        if active_only:
            query = query.where(CompetitorChannel.is_active.is_(True))
        result = await session.execute(query)
        return list(result.scalars())

    @staticmethod
    async def get_channel(session: AsyncSession, username: str) -> CompetitorChannel | None:
        clean = normalize_username(username)
        result = await session.execute(
            select(CompetitorChannel).where(CompetitorChannel.username == clean)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def add_channel(session: AsyncSession, username: str) -> tuple[CompetitorChannel | None, str]:
        clean = normalize_username(username)
        if not clean:
            return None, "Kanal nomi kiritilmagan."
        if not USERNAME_PATTERN.match(clean):
            return None, f"Noto'g'ri kanal nomi: @{clean}"

        existing = await ChannelManager.get_channel(session, clean)
        if existing:
            if existing.is_active:
                return existing, f"@{clean} allaqachon kuzatilmoqda."
            existing.is_active = True
            await session.flush()
            return existing, f"✅ @{clean} qayta faollashtirildi."

        channel = CompetitorChannel(username=clean, is_active=True)
        session.add(channel)
        await session.flush()
        return channel, f"✅ @{clean} qo'shildi va kuzatish boshlandi."

    @staticmethod
    async def add_channels(session: AsyncSession, usernames: list[str]) -> list[str]:
        messages: list[str] = []
        for username in usernames:
            _, msg = await ChannelManager.add_channel(session, username)
            messages.append(msg)
        return messages

    @staticmethod
    async def remove_channel(session: AsyncSession, username: str) -> tuple[bool, str]:
        clean = normalize_username(username)
        channel = await ChannelManager.get_channel(session, clean)
        if not channel:
            return False, f"@{clean} topilmadi."
        if not channel.is_active:
            return False, f"@{clean} allaqachon o'chirilgan."
        channel.is_active = False
        await session.flush()
        return True, f"🛑 @{clean} kuzatishdan olib tashlandi."

    @staticmethod
    async def format_channel_list(channels: list[CompetitorChannel]) -> str:
        if not channels:
            return "📭 Hozircha kuzatilayotgan kanal yo'q.\n\nKanal qo'shish: /qoshish @kanal_nomi"
        lines = ["📡 <b>Kuzatilayotgan kanallar:</b>\n"]
        for i, ch in enumerate(channels, 1):
            title = f" ({ch.title})" if ch.title else ""
            status = "✅" if ch.is_active else "⏸"
            lines.append(f"{i}. {status} @{ch.username}{title}")
        lines.append(f"\n<b>Jami:</b> {len(channels)} ta kanal")
        return "\n".join(lines)
