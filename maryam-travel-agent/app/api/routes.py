from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models.database import AnalyticsReport, CompetitorChannel
from app.services.analytics import TourComparator
from app.services.channel_manager import ChannelManager
from app.services.reporting import AnalyticsEngine

router = APIRouter(prefix="/api", tags=["analytics"])


class ChannelCreate(BaseModel):
    username: str


class ChannelResponse(BaseModel):
    id: int
    username: str
    title: str | None
    is_active: bool

    model_config = {"from_attributes": True}


@router.get("/dashboard")
async def get_dashboard(session: AsyncSession = Depends(get_session)):
    engine = AnalyticsEngine()
    return await engine.get_dashboard_data(session)


@router.get("/channels", response_model=list[ChannelResponse])
async def list_channels(
    active_only: bool = True,
    session: AsyncSession = Depends(get_session),
):
    return await ChannelManager.list_channels(session, active_only=active_only)


@router.post("/channels", response_model=ChannelResponse)
async def add_channel(data: ChannelCreate, session: AsyncSession = Depends(get_session)):
    channel, message = await ChannelManager.add_channel(session, data.username)
    if not channel:
        raise HTTPException(400, message)
    await session.commit()
    await session.refresh(channel)
    return channel


@router.delete("/channels/{channel_id}")
async def remove_channel(channel_id: int, session: AsyncSession = Depends(get_session)):
    channel = await session.get(CompetitorChannel, channel_id)
    if not channel:
        raise HTTPException(404, "Kanal topilmadi")
    _, message = await ChannelManager.remove_channel(session, channel.username)
    await session.commit()
    return {"ok": True, "message": message}


@router.delete("/channels/by-username/{username}")
async def remove_channel_by_username(
    username: str, session: AsyncSession = Depends(get_session)
):
    ok, message = await ChannelManager.remove_channel(session, username)
    if not ok:
        raise HTTPException(404, message)
    await session.commit()
    return {"ok": True, "message": message}


@router.get("/compare")
async def compare_tours(
    destination: str | None = None,
    limit: int = 20,
    session: AsyncSession = Depends(get_session),
):
    return await TourComparator.compare_similar_tours(session, destination, limit)


@router.get("/reports")
async def list_reports(
    report_type: str | None = None,
    limit: int = 10,
    session: AsyncSession = Depends(get_session),
):
    query = select(AnalyticsReport).order_by(AnalyticsReport.created_at.desc()).limit(limit)
    if report_type:
        query = query.where(AnalyticsReport.report_type == report_type)
    result = await session.execute(query)
    reports = result.scalars().all()
    return [
        {
            "id": r.id,
            "type": r.report_type,
            "period_start": r.period_start.isoformat(),
            "period_end": r.period_end.isoformat(),
            "summary": r.summary,
            "created_at": r.created_at.isoformat(),
        }
        for r in reports
    ]


@router.post("/reports/generate/{report_type}")
async def generate_report(
    report_type: str,
    session: AsyncSession = Depends(get_session),
):
    if report_type not in ("daily", "weekly"):
        raise HTTPException(400, "report_type: daily yoki weekly bo'lishi kerak")

    days = 1 if report_type == "daily" else 7
    engine = AnalyticsEngine()
    report = await engine.generate_report(session, report_type, days)
    await session.commit()
    return {
        "id": report.id,
        "type": report.report_type,
        "summary": report.summary,
        "created_at": report.created_at.isoformat(),
    }
