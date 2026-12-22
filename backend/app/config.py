from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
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
    generation_checkpoint_path: str = Field(default="")
    # Preferred outline size only. The pipeline validates against the range below,
    # so stories can breathe instead of being forced into an exact page count.
    story_page_count: int = Field(default=0, ge=0, le=20)
    story_page_count_min: int = Field(default=6, ge=1, le=20)
    story_page_count_max: int = Field(default=12, ge=1, le=24)
    story_page_min_words: int = Field(default=350, ge=100, le=1000)
    story_page_target_min_words: int = Field(default=500, ge=200, le=1500)
    story_page_target_max_words: int = Field(default=850, ge=300, le=1800)
    story_page_max_words: int = Field(default=1200, ge=500, le=2500)
    # Per-page pacing bounds from the outline's "brief"/"standard"/"expansive"
    # tag, applied instead of the flat page_min_words/page_max_words bounds
    # above wherever a page's outline pacing is known.
    page_pacing_brief_min_words: int = Field(default=350, ge=100, le=1000)
    page_pacing_brief_max_words: int = Field(default=550, ge=200, le=1200)
    page_pacing_standard_min_words: int = Field(default=600, ge=200, le=1500)
    page_pacing_standard_max_words: int = Field(default=900, ge=300, le=1800)
    page_pacing_expansive_min_words: int = Field(default=900, ge=300, le=1800)
    page_pacing_expansive_max_words: int = Field(default=1200, ge=500, le=2500)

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
    embedding_model: str = Field(default="gemini-embedding-001")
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

    # Gemini 3.5 Flash — Native Google GenAI SDK
    # Gemini 3.x is tuned for temperature 1.0; lower values flatten prose and
    # breed repetition. Keep every PROSE-path call at 1.0 (QA graders excepted).
    gemini_outline_temperature: float = Field(default=1.0)
    gemini_outline_max_tokens: int = Field(default=64000)
    gemini_outline_thinking_budget: int = Field(default=4096, ge=0)
    gemini_qa_temperature: float = Field(default=0.18)
    gemini_qa_max_tokens: int = Field(default=32000)
    gemini_qa_thinking_budget: int = Field(default=2048, ge=0)
    # Adversarial cold-read editor is a critic, not a scorer. It keeps deep
    # thinking but runs at a low temperature so its diagnosis (and JSON) is
    # reproducible round to round — hot sampling made it oscillate and its
    # self-graded "passed" flag contradict its own numeric score.
    gemini_adversarial_temperature: float = Field(default=0.35)
    gemini_adversarial_thinking_budget: int = Field(default=4096, ge=0)
    # Bounded output cap for the adversarial editor specifically: its report is
    # tiny, but at the shared 32k QA cap this model occasionally ran away into a
    # multi-minute, ~30k-token empty generation. Cap it well below that.
    gemini_adversarial_max_tokens: int = Field(default=12000, ge=2048)
    gemini_image_prompt_temperature: float = Field(default=0.3)
    gemini_image_prompt_max_tokens: int = Field(default=4096)
    gemini_image_prompt_thinking_budget: int = Field(default=0, ge=0)
    gemini_outline_review_temperature: float = Field(default=0.25)
    gemini_outline_review_max_tokens: int = Field(default=8192)
    gemini_outline_review_thinking_budget: int = Field(default=1024, ge=0)
    story_outline_review_max_revisions: int = Field(default=2, ge=0, le=5)
    gemini_story_doctor_temperature: float = Field(default=1.0)
    gemini_story_doctor_max_tokens: int = Field(default=20000)
    gemini_story_doctor_thinking_budget: int = Field(default=4096, ge=0)
    gemini_line_edit_temperature: float = Field(default=1.0)
    gemini_line_edit_max_tokens: int = Field(default=64000)
    gemini_line_edit_thinking_budget: int = Field(default=1024, ge=0)
    gemini_batch_enabled: bool = Field(default=False)
    gemini_batch_poll_seconds: float = Field(default=20.0, ge=2.0)
    gemini_batch_timeout_seconds: float = Field(default=900.0, ge=60.0)
    gemini_batch_min_requests: int = Field(default=3, ge=2, le=32)
    gemini_cache_enabled: bool = Field(default=True)
    # Caches are only reused within one story's lifecycle (~30-45 min incl.
    # revision loops); cache storage is billed per token-hour, so a long TTL
    # is pure waste.
    gemini_cache_ttl_seconds: int = Field(default=3600, ge=300)
    gemini_cache_min_chars: int = Field(default=8000, ge=1000)
    gemini_native_tools_enabled: bool = Field(default=True)
    story_doctor_enabled: bool = Field(default=True)
    adversarial_repair_enabled: bool = Field(default=True)
    # Kept above qa_gate_adversarial (0.85) so the surgical repair path stays
    # reachable in the [0.85, 0.92) band above the hard gate.
    adversarial_repair_threshold: float = Field(default=0.92, ge=0.0, le=1.0)
    story_line_edit_enabled: bool = Field(default=True)
    story_line_edit_repeat_issue_min: int = Field(default=2, ge=1, le=20)
    story_memory_limit_per_empire: int = Field(default=120, ge=0, le=500)
    story_memory_global_limit: int = Field(default=80, ge=0, le=500)
    story_phrase_repeat_limit: int = Field(default=3, ge=2, le=10)
    image_visual_qa_enabled: bool = Field(default=True)
    image_visual_qa_threshold: float = Field(default=0.6, ge=0.0, le=1.0)
    image_visual_qa_max_retries: int = Field(default=2, ge=0, le=3)
    image_generation_pause_seconds: float = Field(default=2.0, ge=0.0, le=30.0)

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

    # Ollama Cloud
    ollama_cloud_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("OLLAMA_KEY", "OLLAMA_CLOUD_API_KEY"),
    )
    ollama_cloud_base_url: str = Field(default="https://ollama.com")
    ollama_request_timeout_seconds: float = Field(default=420.0)
    # Explicit context window for GLM calls. num_ctx is the TOTAL window
    # (prompt + reasoning + generated output), so with think=True on the
    # whole-story editorial passes it must hold the ~8-20k-token prompt, the
    # reasoning trace, AND the full multi-page JSON rewrite (max_tokens=64000)
    # without truncating the JSON. 64k gives generous headroom; GLM-5.2's real
    # window is ~1M so this is cheap. Without it Ollama auto-picks a tiny
    # default and silently truncates.
    ollama_num_ctx: int = Field(default=65536, ge=2048)

    # ------------------------------------------------------------------
    # Hybrid Model Strategy (May 2026)
    # Gemini 3.5 Flash remains the control-plane model for outline/schema,
    # QA, and image prompts. GLM 5.2 is the default creative prose model via
    # Ollama because it handles long-form story voice and full-story edits
    # better than smaller control models.
    # ------------------------------------------------------------------

    # Model 1 — Outline / schema planning
    outline_model: str = Field(
        default="gemini-3.5-flash",
        validation_alias=AliasChoices("OUTLINE_MODEL", "STORY_WRITER_MODEL"),
    )
    outline_temperature: float = Field(default=1.0)
    outline_max_tokens: int = Field(default=64000)
    outline_think: bool = Field(default=True)
    outline_thinking_budget: int = Field(default=4096, ge=0)

    # Legacy name kept for backwards compatibility with scripts/env files.
    story_writer_model: str = Field(default="gemini-3.5-flash")
    story_writer_temperature: float = Field(default=1.0)
    story_writer_max_tokens: int = Field(default=64000)

    # Model 2 — Page writing
    page_writer_model: str = Field(default="glm-5.2")
    # GLM's creative strength shows up at a warmer temperature. Keep thinking
    # off for Ollama GLM; it improves response stability and avoids hidden
    # reasoning consuming the prose budget.
    page_writer_temperature: float = Field(default=0.9)
    page_writer_max_tokens: int = Field(default=8000)
    page_writer_think: bool = Field(default=False)
    gemini_page_thinking_budget: int = Field(default=2048, ge=0)

    # Model 2b — Whole-story polish / humanization
    story_doctor_model: str = Field(default="glm-5.2")
    story_doctor_temperature: float = Field(default=0.8)
    story_doctor_max_tokens: int = Field(default=20000)
    story_doctor_think: bool = Field(default=False)
    story_doctor_thinking_budget: int = Field(default=4096, ge=0)
    line_edit_model: str = Field(default="glm-5.2")
    line_edit_temperature: float = Field(default=0.75)
    line_edit_max_tokens: int = Field(default=64000)
    line_edit_think: bool = Field(default=False)
    line_edit_thinking_budget: int = Field(default=1024, ge=0)
    ai_prose_pass_enabled: bool = Field(default=True)
    ai_prose_pass_model: str = Field(default="glm-5.2")
    ai_prose_pass_temperature: float = Field(default=0.75)
    ai_prose_pass_max_tokens: int = Field(default=64000)
    ai_prose_pass_think: bool = Field(default=False)
    ai_prose_pass_thinking_budget: int = Field(default=1024, ge=0)
    ai_prose_pass_hard_retry_limit: int = Field(default=1, ge=0, le=3)
    adversarial_repair_model: str = Field(default="glm-5.2")
    adversarial_repair_temperature: float = Field(default=0.72)
    adversarial_repair_max_tokens: int = Field(default=64000)
    # Keep GLM repair non-thinking for predictable long-form prose and lower
    # latency; structural judgment comes from the Gemini adversarial report.
    adversarial_repair_think: bool = Field(default=False)
    adversarial_repair_thinking_budget: int = Field(default=1024, ge=0)

    # Model 3 — Image prompts
    flash_model: str = Field(default="gemini-3.5-flash")
    flash_temperature: float = Field(default=0.5)
    flash_max_tokens: int = Field(default=4096)
    image_prompt_model: str = Field(default="glm-5.2")
    image_prompt_temperature: float = Field(default=0.55)
    image_prompt_max_tokens: int = Field(default=4096)
    image_prompt_think: bool = Field(default=False)
    image_prompt_thinking_budget: int = Field(default=0, ge=0)

    # Model 4 — QA
    qa_model: str = Field(default="gemini-3.5-flash")
    qa_temperature: float = Field(default=0.2)
    qa_max_tokens: int = Field(default=32000)
    qa_think: bool = Field(default=False)

    # Model 4b — Literary QA (cross-family judge via Ollama, avoids the
    # same-family blind spots a Gemini judge has for Gemini-authored prose)
    literary_qa_model: str = Field(default="kimi-k2.6:cloud")
    literary_qa_temperature: float = Field(default=0.2)
    literary_qa_max_tokens: int = Field(default=32000)
    literary_qa_think: bool = Field(default=False)

    # Model 4c — Adversarial Editor (cross-family judge via Ollama, same
    # rationale as literary_qa_model)
    adversarial_qa_model: str = Field(default="kimi-k2.6:cloud")
    adversarial_qa_temperature: float = Field(default=0.35)
    adversarial_qa_max_tokens: int = Field(default=12000)
    adversarial_qa_think: bool = Field(default=False)

    # QA aggregation — weighted-score weights (must sum to ~1.0) and pass gates
    qa_weight_historical: float = Field(default=0.32, ge=0.0, le=1.0)
    qa_weight_tone: float = Field(default=0.23, ge=0.0, le=1.0)
    qa_weight_coherence: float = Field(default=0.15, ge=0.0, le=1.0)
    qa_weight_continuity: float = Field(default=0.15, ge=0.0, le=1.0)
    qa_weight_literary: float = Field(default=0.15, ge=0.0, le=1.0)
    qa_gate_historical: float = Field(default=0.80, ge=0.0, le=1.0)
    qa_gate_tone: float = Field(default=0.88, ge=0.0, le=1.0)
    qa_gate_coherence: float = Field(default=0.80, ge=0.0, le=1.0)
    qa_gate_continuity: float = Field(default=0.80, ge=0.0, le=1.0)
    qa_gate_literary: float = Field(default=0.84, ge=0.0, le=1.0)
    qa_gate_weighted: float = Field(default=0.84, ge=0.0, le=1.0)
    # Guarded by adversarial_available in qa_aggregator: an unavailable/empty
    # adversarial report never fails this gate.
    qa_gate_adversarial: float = Field(default=0.85, ge=0.0, le=1.0)

    # Model 5 — Story Director / Catalog (season planning)
    director_model: str = Field(default="gemini-3.5-flash")
    director_temperature: float = Field(default=1.0)
    director_max_tokens: int = Field(default=64000)
    director_think: bool = Field(default=True)
    director_thinking_budget: int = Field(default=4096, ge=0)
    catalog_wave_size: int = Field(default=20, ge=1, le=40)
    catalog_min_wave_size: int = Field(default=14, ge=1, le=40)
    # Calibrated against gemini-embedding-001 on the live corpus (2026-07):
    # all-pairs cosine runs min≈0.80 / median≈0.88 / p90≈0.90, and true
    # premise duplicates sit at >=0.93 — a gate below ~0.90 rejects everything.
    catalog_similarity_threshold: float = Field(default=0.92, ge=0.0, le=1.0)
    catalog_memory_scan_limit: int = Field(default=300, ge=0, le=2000)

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
