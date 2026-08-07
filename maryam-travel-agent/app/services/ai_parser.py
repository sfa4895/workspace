import json
import logging
from typing import Any

from openai import AsyncOpenAI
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


class AIPostParser:
  def __init__(self) -> None:
      settings = get_settings()
      self.client = AsyncOpenAI(api_key=settings.openai_api_key)
      self.model = settings.openai_model

  async def parse_post(self, text: str, channel_name: str = "") -> ExtractionResult:
      if not text or len(text.strip()) < 10:
          return ExtractionResult(is_tour_post=False, summary="Qisqa yoki bo'sh post")

      user_content = f"Kanal: {channel_name}\n\nPost matni:\n{text}"

      try:
          response = await self.client.chat.completions.create(
              model=self.model,
              messages=[
                  {"role": "system", "content": EXTRACTION_PROMPT},
                  {"role": "user", "content": user_content},
              ],
              response_format={
                  "type": "json_schema",
                  "json_schema": {
                      "name": "tour_extraction",
                      "schema": {
                          "type": "object",
                          "properties": {
                              "tours": {
                                  "type": "array",
                                  "items": {
                                      "type": "object",
                                      "properties": {
                                          "country": {"type": ["string", "null"]},
                                          "city": {"type": ["string", "null"]},
                                          "hotel": {"type": ["string", "null"]},
                                          "destination": {"type": ["string", "null"]},
                                          "departure_date": {"type": ["string", "null"]},
                                          "duration_days": {"type": ["integer", "null"]},
                                          "price": {"type": ["number", "null"]},
                                          "currency": {"type": ["string", "null"]},
                                          "has_flight": {"type": ["boolean", "null"]},
                                          "is_promotion": {"type": "boolean"},
                                          "promotion_text": {"type": ["string", "null"]},
                                      },
                                  },
                              },
                              "is_tour_post": {"type": "boolean"},
                              "summary": {"type": "string"},
                          },
                          "required": ["tours", "is_tour_post", "summary"],
                      },
                  },
              },
              temperature=0.1,
          )

          raw = response.choices[0].message.content or "{}"
          data: dict[str, Any] = json.loads(raw)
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

      try:
          response = await self.client.chat.completions.create(
              model=self.model,
              messages=[
                  {
                      "role": "system",
                      "content": "Siz turizm bozoridagi raqobatchilar tahlilchisisiz. Qisqa, amaliy xulosalar bering.",
                  },
                  {"role": "user", "content": prompt},
              ],
              temperature=0.3,
              max_tokens=1500,
          )
          return response.choices[0].message.content or "Hisobot yaratilmadi."
      except Exception:
          logger.exception("Hisobot yaratishda xatolik")
          return "Hisobot yaratishda xatolik yuz berdi."
