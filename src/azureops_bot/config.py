from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    microsoft_app_id: str = Field(default="", alias="MICROSOFT_APP_ID")
    microsoft_app_password: str = Field(default="", alias="MICROSOFT_APP_PASSWORD")
    port: int = Field(default=3978, alias="PORT")
    provider: str = Field(default="mock", alias="AZUREOPS_PROVIDER")
    allowed_subscriptions: list[str] = Field(
        default_factory=list,
        alias="AZUREOPS_ALLOWED_SUBSCRIPTIONS",
    )
    allowed_resource_groups: list[str] = Field(
        default_factory=list,
        alias="AZUREOPS_ALLOWED_RESOURCE_GROUPS",
    )
    default_metric_window: str = Field(default="1h", alias="AZUREOPS_DEFAULT_METRIC_WINDOW")

    @field_validator("allowed_subscriptions", "allowed_resource_groups", mode="before")
    @classmethod
    def split_csv(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return value
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
