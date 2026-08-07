import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import (
    AnalyticsReport,
    ChannelPost,
    CompetitorChannel,
    TourOffer,
)
from app.services.ai_parser import AIPostParser

logger = logging.getLogger(__name__)


class AnalyticsEngine:
    def __init__(self) -> None:
        self.parser = AIPostParser()

    async def collect_period_stats(
        self, session: AsyncSession, days: int = 1
    ) -> dict:
        since = datetime.now(timezone.utc) - timedelta(days=days)

        posts_count = await session.scalar(
            select(func.count(ChannelPost.id)).where(ChannelPost.created_at >= since)
        )
        tours_count = await session.scalar(
            select(func.count(TourOffer.id)).where(TourOffer.created_at >= since)
        )
        promotions_count = await session.scalar(
            select(func.count(TourOffer.id)).where(
                TourOffer.created_at >= since,
                TourOffer.is_promotion.is_(True),
            )
        )

        active_channels = await session.execute(
            select(CompetitorChannel.username, func.count(ChannelPost.id).label("posts"))
            .join(ChannelPost)
            .where(ChannelPost.created_at >= since)
            .group_by(CompetitorChannel.id)
            .order_by(func.count(ChannelPost.id).desc())
            .limit(10)
        )
        top_channels = [
            {"channel": row.username, "posts": row.posts} for row in active_channels
        ]

        top_destinations = await session.execute(
            select(TourOffer.destination, func.count(TourOffer.id).label("count"))
            .where(TourOffer.created_at >= since, TourOffer.destination.isnot(None))
            .group_by(TourOffer.destination)
            .order_by(func.count(TourOffer.id).desc())
            .limit(10)
        )
        destinations = [
            {"destination": row.destination, "count": row.count}
            for row in top_destinations
        ]

        cheapest_offers = await session.execute(
            select(TourOffer, CompetitorChannel)
            .join(CompetitorChannel)
            .where(
                TourOffer.created_at >= since,
                TourOffer.is_cheapest_in_group.is_(True),
                TourOffer.price_usd.isnot(None),
            )
            .order_by(TourOffer.price_usd)
            .limit(10)
        )
        cheapest = [
            {
                "destination": offer.destination,
                "channel": ch.username,
                "price_usd": offer.price_usd,
                "price": offer.price,
                "currency": offer.currency,
            }
            for offer, ch in cheapest_offers
        ]

        new_destinations = await session.execute(
            select(TourOffer.destination, CompetitorChannel.username)
            .join(CompetitorChannel)
            .where(TourOffer.created_at >= since, TourOffer.destination.isnot(None))
            .group_by(TourOffer.destination, CompetitorChannel.username)
            .having(func.min(TourOffer.created_at) >= since)
            .limit(10)
        )
        new_dests = [
            {"destination": row.destination, "channel": row.username}
            for row in new_destinations
        ]

        return {
            "period_days": days,
            "total_posts": posts_count or 0,
            "total_tours": tours_count or 0,
            "promotions": promotions_count or 0,
            "top_active_channels": top_channels,
            "top_destinations": destinations,
            "cheapest_offers": cheapest,
            "new_destinations": new_dests,
        }

    async def generate_report(
        self, session: AsyncSession, report_type: str, days: int
    ) -> AnalyticsReport:
        stats = await self.collect_period_stats(session, days)
        summary = await self.parser.generate_report_summary(stats, report_type)

        now = datetime.now(timezone.utc)
        report = AnalyticsReport(
            report_type=report_type,
            period_start=now - timedelta(days=days),
            period_end=now,
            summary=summary,
            data_json=str(stats),
        )
        session.add(report)
        await session.flush()
        return report

    async def get_dashboard_data(self, session: AsyncSession) -> dict:
        daily = await self.collect_period_stats(session, days=1)
        weekly = await self.collect_period_stats(session, days=7)

        total_channels = await session.scalar(select(func.count(CompetitorChannel.id)))
        total_posts = await session.scalar(select(func.count(ChannelPost.id)))
        total_tours = await session.scalar(select(func.count(TourOffer.id)))

        recent_posts = await session.execute(
            select(ChannelPost, CompetitorChannel)
            .join(CompetitorChannel)
            .order_by(ChannelPost.created_at.desc())
            .limit(20)
        )
        posts = [
            {
                "id": p.id,
                "channel": ch.username,
                "text": (p.text or "")[:200],
                "posted_at": p.posted_at.isoformat() if p.posted_at else None,
                "status": p.status,
            }
            for p, ch in recent_posts
        ]

        return {
            "totals": {
                "channels": total_channels or 0,
                "posts": total_posts or 0,
                "tours": total_tours or 0,
            },
            "today": daily,
            "week": weekly,
            "recent_posts": posts,
        }
