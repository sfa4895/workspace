import json
import logging
import re
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from app.config import get_settings

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """Siz Maryam Travel uchun raqobatchi tur firmalarining Telegram postlarini tahlil qiluvchi AI agentsiz.

Post matnidan barcha tur takliflarini ajrating. Har bir tur uchun quyidagi maydonlarni aniqlang:
- country: davlat
- city: shahar
- hotel: mehmonxona nomi
- destination: yo'nalish (masalan "Turkiya, Antalya")
- departure_date: jo'nash sanasi (YYYY-MM-DD yoki matn)
- duration_days: tur davomiyligi kunlarda
- price: narx raqami
- currency: valyuta (USD, UZS, EUR va hokazo)
- has_flight: aviachipta bormi (true/false)
- is_promotion: aksiya/chegirma bormi (true/false)
- promotion_text: aksiya tafsilotlari

Agar postda bir nechta tur bo'lsa, har birini alohida qaytaring.
Agar tur taklifi bo'lmasa, bo'sh ro'yxat qaytaring.

Faqat JSON formatida javob bering."""

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "tours": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "country": {"type": "string"},
                    "city": {"type": "string"},
                    "hotel": {"type": "string"},
                    "destination": {"type": "string"},
                    "departure_date": {"type": "string"},
                    "duration_days": {"type": "integer"},
                    "price": {"type": "number"},
                    "currency": {"type": "string"},
                    "has_flight": {"type": "boolean"},
                    "is_promotion": {"type": "boolean"},
                    "promotion_text": {"type": "string"},
                },
            },
        },
        "is_tour_post": {"type": "boolean"},
        "summary": {"type": "string"},
    },
    "required": ["tours", "is_tour_post", "summary"],
}


class ExtractedTour(BaseModel):
    country: str | None = None
    city: str | None = None
    hotel: str | None = None
    destination: str | None = None
    departure_date: str | None = None
    duration_days: int | None = None
    price: float | None = None
    currency: str | None = "USD"
    has_flight: bool | None = None
    is_promotion: bool = False
    promotion_text: str | None = None


class ExtractionResult(BaseModel):
    tours: list[ExtractedTour] = Field(default_factory=list)
    is_tour_post: bool = False
    summary: str = ""


def _extract_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


class AIPostParser:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model = settings.gemini_model

    async def _generate(self, system: str, user: str, json_mode: bool = False) -> str:
        config_kwargs: dict[str, Any] = {"temperature": 0.1}
        if json_mode:
            config_kwargs["response_mime_type"] = "application/json"
            config_kwargs["response_schema"] = RESPONSE_SCHEMA

        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=f"{system}\n\n{user}",
            config=types.GenerateContentConfig(**config_kwargs),
        )
        return response.text or "{}"

    async def parse_post(self, text: str, channel_name: str = "") -> ExtractionResult:
        if not text or len(text.strip()) < 10:
            return ExtractionResult(is_tour_post=False, summary="Qisqa yoki bo'sh post")

        user_content = f"Kanal: {channel_name}\n\nPost matni:\n{text}"

        try:
            raw = await self._generate(EXTRACTION_PROMPT, user_content, json_mode=True)
            data: dict[str, Any] = _extract_json(raw)
            tours = [ExtractedTour(**t) for t in data.get("tours", [])]
            return ExtractionResult(
                tours=tours,
                is_tour_post=data.get("is_tour_post", bool(tours)),
                summary=data.get("summary", ""),
            )
        except Exception:
            logger.exception("AI parsing xatosi")
            return ExtractionResult(is_tour_post=False, summary="Tahlil qilishda xatolik")

    async def generate_report_summary(self, data: dict[str, Any], report_type: str) -> str:
        prompt = f"""Maryam Travel uchun {report_type} raqobatchilar tahlili hisobotini yozing.
O'zbek tilida, qisqa va aniq biznes xulosalar bilan. Raqamlar va konkret faktlar bo'lsin.

Ma'lumotlar:
{json.dumps(data, ensure_ascii=False, indent=2, default=str)}"""

        system = "Siz turizm bozoridagi raqobatchilar tahlilchisisiz. Qisqa, amaliy xulosalar bering."

        try:
            result = await self._generate(system, prompt, json_mode=False)
            return result or "Hisobot yaratilmadi."
        except Exception:
            logger.exception("Hisobot yaratishda xatolik")
            return "Hisobot yaratishda xatolik yuz berdi."
