from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_PATH = str(Path(__file__).resolve().parents[2] / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Project
    project_name: str = Field(default="indian-empires-storybook")
    environment: str = Field(default="development")
    debug: bool = Field(default=False)

    # Firebase
    firebase_project_id: str = Field(default="")
    firebase_api_key: str = Field(default="")
    firebase_auth_domain: str = Field(default="")
    firebase_database_url: str = Field(default="")
    firebase_storage_bucket: str = Field(default="")
    firebase_messaging_sender_id: str = Field(default="")
    firebase_app_id: str = Field(default="")
    google_cloud_auth_mode: str = Field(default="adc")
    google_application_credentials: str = Field(default="")

    # Firestore
    firestore_project_id: str = Field(default="")
    firestore_database: str = Field(default="default")
    firestore_location: str = Field(default="asia-south1")

    # GCS
    gcs_bucket_name: str = Field(default="")
    gcs_location: str = Field(default="asia-south1")
    gcs_project_id: str = Field(default="")
    gcs_signing_service_account: str = Field(default="")

    # Gemini / Vertex
    gemini_api_key: str = Field(default="")
    gemini_use_vertex_ai: bool = Field(default=False)
    gemini_vertex_project_id: str = Field(default="")
    gemini_vertex_location: str = Field(default="global")
    gemini_text_model: str = Field(default="gemini-3.5-flash")
    gemini_request_timeout_seconds: float = Field(default=420.0, ge=30.0)
    vertex_ai_project_id: str = Field(default="")
    vertex_ai_location: str = Field(default="asia-south1")
    # Imagen 3/4 were deprecated by Google in Mar 2026 (migration deadline
    # 2026-06-30). Nano-banana-family Gemini image models are cheaper and
    # support reference images; deprecated Imagen 4 stays as a last resort.
    vertex_ai_imagen_model: str = Field(default="gemini-3.1-flash-lite-image")
    vertex_ai_imagen_models: str = Field(
        default=(
            "gemini-3.1-flash-lite-image,gemini-2.5-flash-image,imagen-4.0-generate-001"
        )
    )
    gemini_cache_enabled: bool = Field(default=True)
    # Cache storage is billed per token-hour, so a long TTL is pure waste.
    gemini_cache_ttl_seconds: int = Field(default=3600, ge=300)
    gemini_cache_min_chars: int = Field(default=8000, ge=1000)

    # Sarvam reader Q&A
    sarvam_api_key: str = Field(default="")
    sarvam_base_url: str = Field(default="https://api.sarvam.ai")
    sarvam_model: str = Field(default="sarvam-105b")
    sarvam_top_p: float = Field(default=1.0, ge=0.0, le=1.0)
    sarvam_reasoning_effort: str = Field(default="none")
    sarvam_max_requests_per_minute: int = Field(default=40, ge=1, le=600)
    sarvam_timeout_seconds: float = Field(default=90.0, ge=5.0)
    reader_qa_daily_limit: int = Field(default=30, ge=1, le=500)
    # Ceiling for all readers together, so fake accounts cannot run up a bill.
    reader_qa_site_daily_limit: int = Field(default=1000, ge=1, le=100_000)
    # Oldest consent record that may use the owl. Keep in step with
    # CONSENT_VERSION in frontend/lib/user-consent.ts.
    reader_qa_min_consent_version: str = Field(default="2026-12")
    reader_qa_max_tokens: int = Field(default=4096, ge=128, le=4096)
    # Smallest token batch flushed to the SSE client; also the lookahead used to
    # withhold the machine-only <<<OWL_META>>> tail from the streamed answer.
    reader_qa_stream_chunk_min_chars: int = Field(default=24, ge=1, le=2048)
    reader_qa_thread_max_messages: int = Field(default=20, ge=2, le=200)

    # Writes the owl's suggested questions (scripts/generate_reader_qa_starters.py)
    flash_model: str = Field(default="gemini-3.5-flash")

    # FastAPI / Backend
    backend_host: str = Field(default="0.0.0.0")
    backend_port: int = Field(default=8000)
    backend_workers: int = Field(default=4)
    backend_reload: bool = Field(default=True)
    backend_public_url: str = Field(default="")
    gcs_image_url_mode: str = Field(default="signed")

    # CORS
    cors_origins: str = Field(default="http://localhost:3000")

    # Per visitor address and per server instance. Generous enough for a class
    # of readers behind one school connection.
    public_requests_per_minute: int = Field(default=300, ge=1)
    public_stories_per_hour: int = Field(default=600, ge=1)

    # Admin
    admin_api_key: str = Field(default="")

    # Prometheus
    prometheus_enabled: bool = Field(default=False)
    metrics_port: int = Field(default=9090)

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]

    @property
    def firebase_credentials_path(self) -> str | None:
        if self.google_cloud_auth_mode.lower() not in {
            "service_account",
            "service-account",
            "service_account_file",
        }:
            return None
        path = self.google_application_credentials
        if path and os.path.isfile(path):
            return path
        return None


@lru_cache
def get_settings() -> Settings:
    return Settings()
