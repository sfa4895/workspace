from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    telegram_api_id: int
    telegram_api_hash: str
    telegram_session_name: str = "maryam_travel_session"
    telegram_bot_token: str
    telegram_alert_chat_id: int
    telegram_admin_ids: str = ""

    gemini_api_key: str
    gemini_model: str = "gemini-2.0-flash"

    database_url: str = "sqlite+aiosqlite:///./data/maryam_travel.db"

    poll_interval_seconds: int = 60
    competitor_channels: str = ""

    daily_report_hour: int = 8
    weekly_report_day: str = "mon"
    weekly_report_hour: int = 9

    api_host: str = "0.0.0.0"
    api_port: int = 8000

    @property
    def channel_list(self) -> list[str]:
        if not self.competitor_channels.strip():
            return []
        return [c.strip() for c in self.competitor_channels.split(",") if c.strip()]

    @property
    def admin_id_list(self) -> list[int]:
        if not self.telegram_admin_ids.strip():
            return []
        return [int(x.strip()) for x in self.telegram_admin_ids.split(",") if x.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
