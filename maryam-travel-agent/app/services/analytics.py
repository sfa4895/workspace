import hashlib
import logging
from datetime import datetime, timezone

from rapidfuzz import fuzz
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import (
    AlertLog,
    ChannelPost,
    CompetitorChannel,
    PostStatus,
    PriceHistory,
    TourOffer,
)
from app.services.ai_parser import AIPostParser, ExtractedTour

logger = logging.getLogger(__name__)

# Taxminiy valyuta kurslari (USD ga)
CURRENCY_TO_USD = {
    "USD": 1.0,
    "UZS": 1 / 12600,
    "EUR": 1.08,
    "RUB": 0.011,
    "AED": 0.27,
    "TRY": 0.029,
}


def to_usd(price: float | None, currency: str | None) -> float | None:
    if price is None:
        return None
    rate = CURRENCY_TO_USD.get((currency or "USD").upper(), 1.0)
    return round(price * rate, 2)


def build_match_group_id(tour: ExtractedTour) -> str:
    key_parts = [
        (tour.country or "").lower().strip(),
        (tour.city or "").lower().strip(),
        (tour.destination or "").lower().strip(),
        str(tour.duration_days or ""),
        (tour.departure_date or "")[:7],
    ]
    key = "|".join(key_parts)
    return hashlib.md5(key.encode()).hexdigest()[:16]


class PostProcessor:
    def __init__(self) -> None:
        self.parser = AIPostParser()

    async def process_post(self, session: AsyncSession, post_id: int) -> list[TourOffer]:
        result = await session.execute(
            select(ChannelPost, CompetitorChannel)
            .join(CompetitorChannel)
            .where(ChannelPost.id == post_id)
        )
        row = result.first()
        if not row:
            return []

        post, channel = row
        if post.status == PostStatus.PARSED.value:
            return list(
                (await session.execute(select(TourOffer).where(TourOffer.post_id == post_id))).scalars()
            )

        text = post.text or post.raw_text or ""
        extraction = await self.parser.parse_post(text, channel.username)

        offers: list[TourOffer] = []
        for tour in extraction.tours:
            if not tour.price and not tour.destination and not tour.country:
                continue

            destination = tour.destination or ", ".join(
                filter(None, [tour.country, tour.city])
            )
            price_usd = to_usd(tour.price, tour.currency)
            group_id = build_match_group_id(tour)

            offer = TourOffer(
                post_id=post.id,
                channel_id=channel.id,
                country=tour.country,
                city=tour.city,
                hotel=tour.hotel,
                destination=destination or None,
                departure_date=tour.departure_date,
                duration_days=tour.duration_days,
                price=tour.price,
                currency=tour.currency,
                price_usd=price_usd,
                has_flight=tour.has_flight,
                is_promotion=tour.is_promotion,
                promotion_text=tour.promotion_text,
                match_group_id=group_id,
                raw_extraction=tour.model_dump_json(),
            )
            session.add(offer)
            offers.append(offer)

        post.status = PostStatus.PARSED.value if offers or not extraction.is_tour_post else PostStatus.FAILED.value
        await session.flush()

        for offer in offers:
            await self._record_price_history(session, offer)
            await self._check_price_change(session, offer, channel)

        await self._update_cheapest_flags(session, offers)
        await self._check_new_destination(
            session, [offer for offer in offers if offer.destination]
        )
        await self._check_promotions(session, offers, channel)

        return offers

    async def _record_price_history(self, session: AsyncSession, offer: TourOffer) -> None:
        session.add(
            PriceHistory(
                tour_offer_id=offer.id,
                channel_id=offer.channel_id,
                destination=offer.destination,
                price=offer.price or 0,
                currency=offer.currency or "USD",
                price_usd=offer.price_usd,
            )
        )

    async def _check_price_change(
        self, session: AsyncSession, offer: TourOffer, channel: CompetitorChannel
    ) -> None:
        if not offer.destination or offer.price_usd is None:
            return

        prev = await session.execute(
            select(PriceHistory)
            .where(
                PriceHistory.channel_id == offer.channel_id,
                PriceHistory.destination == offer.destination,
                PriceHistory.tour_offer_id != offer.id,
            )
            .order_by(PriceHistory.recorded_at.desc())
            .limit(1)
        )
        previous = prev.scalar_one_or_none()
        if not previous or previous.price_usd is None:
            return

        diff_pct = ((offer.price_usd - previous.price_usd) / previous.price_usd) * 100
        if abs(diff_pct) < 5:
            return

        direction = "oshdi" if diff_pct > 0 else "tushdi"
        alert = AlertLog(
            alert_type="price_change",
            title=f"Narx o'zgarishi: {offer.destination}",
            message=(
                f"📊 {channel.username}\n"
                f"Yo'nalish: {offer.destination}\n"
                f"Eski narx: ${previous.price_usd:.0f}\n"
                f"Yangi narx: ${offer.price_usd:.0f}\n"
                f"O'zgarish: {diff_pct:+.1f}% ({direction})"
            ),
        )
        session.add(alert)

    async def _update_cheapest_flags(
        self, session: AsyncSession, new_offers: list[TourOffer]
    ) -> None:
        group_ids = {o.match_group_id for o in new_offers if o.match_group_id}
        for group_id in group_ids:
            result = await session.execute(
                select(TourOffer).where(TourOffer.match_group_id == group_id)
            )
            group_offers = list(result.scalars())
            priced = [o for o in group_offers if o.price_usd is not None]
            if not priced:
                continue

            cheapest = min(priced, key=lambda o: o.price_usd or float("inf"))
            for offer in group_offers:
                offer.is_cheapest_in_group = offer.id == cheapest.id

    async def _check_new_destination(
        self, session: AsyncSession, destinations: list[TourOffer]
    ) -> None:
        for offer in destinations:
            if not offer.destination:
                continue
            existing = await session.execute(
                select(TourOffer.id)
                .where(
                    TourOffer.destination == offer.destination,
                    TourOffer.id != offer.id,
                )
                .limit(1)
            )
            if existing.scalar_one_or_none() is None:
                channel = await session.get(CompetitorChannel, offer.channel_id)
                session.add(
                    AlertLog(
                        alert_type="new_destination",
                        title=f"Yangi yo'nalish: {offer.destination}",
                        message=(
                            f"🆕 Yangi yo'nalish aniqlandi!\n"
                            f"Yo'nalish: {offer.destination}\n"
                            f"Raqobatchi: {channel.username if channel else '?'}\n"
                            f"Narx: {offer.price} {offer.currency}"
                        ),
                    )
                )

    async def _check_promotions(
        self,
        session: AsyncSession,
        offers: list[TourOffer],
        channel: CompetitorChannel,
    ) -> None:
        for offer in offers:
            if not offer.is_promotion:
                continue
            session.add(
                AlertLog(
                    alert_type="promotion",
                    title=f"Aksiya: {channel.username}",
                    message=(
                        f"🔥 Yangi aksiya!\n"
                        f"Raqobatchi: {channel.username}\n"
                        f"Yo'nalish: {offer.destination or 'Noma\'lum'}\n"
                        f"Narx: {offer.price} {offer.currency}\n"
                        f"{offer.promotion_text or ''}"
                    ),
                )
            )


class TourComparator:
    @staticmethod
    async def compare_similar_tours(
        session: AsyncSession, destination: str | None = None, limit: int = 20
    ) -> list[dict]:
        query = select(TourOffer, CompetitorChannel).join(CompetitorChannel)
        if destination:
            query = query.where(TourOffer.destination.ilike(f"%{destination}%"))
        query = query.order_by(TourOffer.created_at.desc()).limit(200)

        result = await session.execute(query)
        rows = result.all()

        groups: dict[str, list[dict]] = {}
        for offer, channel in rows:
            gid = offer.match_group_id or f"ungrouped_{offer.id}"
            groups.setdefault(gid, []).append(
                {
                    "id": offer.id,
                    "channel": channel.username,
                    "destination": offer.destination,
                    "hotel": offer.hotel,
                    "price": offer.price,
                    "currency": offer.currency,
                    "price_usd": offer.price_usd,
                    "duration_days": offer.duration_days,
                    "departure_date": offer.departure_date,
                    "has_flight": offer.has_flight,
                    "is_promotion": offer.is_promotion,
                    "is_cheapest": offer.is_cheapest_in_group,
                    "created_at": offer.created_at.isoformat() if offer.created_at else None,
                }
            )

        comparisons = []
        for group_id, offers in groups.items():
            if len(offers) < 1:
                continue
            priced = [o for o in offers if o.get("price_usd")]
            cheapest = min(priced, key=lambda o: o["price_usd"]) if priced else None
            comparisons.append(
                {
                    "group_id": group_id,
                    "destination": offers[0].get("destination"),
                    "offers_count": len(offers),
                    "competitors": list({o["channel"] for o in offers}),
                    "cheapest": cheapest,
                    "all_offers": offers[:limit],
                }
            )

        comparisons.sort(key=lambda c: c["offers_count"], reverse=True)
        return comparisons[:limit]

    @staticmethod
    def find_similar_destination(dest1: str | None, dest2: str | None, threshold: int = 75) -> bool:
        if not dest1 or not dest2:
            return False
        return fuzz.token_sort_ratio(dest1.lower(), dest2.lower()) >= threshold
