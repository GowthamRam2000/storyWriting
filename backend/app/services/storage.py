from __future__ import annotations

import asyncio
import json
from collections import OrderedDict
from datetime import timedelta
from pathlib import Path
from typing import Any, cast
from urllib.parse import quote

import google.auth
from google.api_core.exceptions import NotFound
from google.auth.transport.requests import Request
from google.cloud import storage  # type: ignore[attr-defined]

from app.config import Settings, get_settings

AUDIO_LANGUAGES = ("en", "ta")
# The working copies, when running from the repository. The deployed image has
# only the backend, so there the texts come from the bucket.
LOCAL_TEXT = Path(__file__).resolve().parents[3] / "data" / "narration"


def _local_text(folder: Path, name: str) -> dict[str, Any] | None:
    def read(path: Path) -> dict[str, Any]:
        return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))

    if name == "index":
        stories = {path.stem: read(path) for path in folder.glob("*.json")}
        return {
            key: {"title": text["title"], "subtitle": text["subtitle"]}
            for key, text in stories.items()
        }
    path = folder / f"{name}.json"
    return read(path) if path.exists() else None


class StorageService:
    _blob_cache: OrderedDict[str, tuple[bytes, str]] = OrderedDict()
    _max_cached_blobs: int = 96

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._client: storage.Client | None = None

    @property
    def client(self) -> storage.Client:
        if self._client is None:
            if self.settings.firebase_credentials_path:
                self._client = storage.Client.from_service_account_json(
                    self.settings.firebase_credentials_path,
                    project=self.settings.gcs_project_id
                    or self.settings.firebase_project_id,
                )
            else:
                self._client = storage.Client(
                    project=self.settings.gcs_project_id
                    or self.settings.firebase_project_id
                )
        return self._client

    @property
    def bucket(self) -> storage.Bucket:
        if not self.settings.gcs_bucket_name:
            raise RuntimeError("GCS_BUCKET_NAME is required for image uploads")
        return self.client.bucket(self.settings.gcs_bucket_name)

    async def upload_image(
        self,
        image_bytes: bytes,
        empire_id: str,
        story_id: str,
        page_number: int | None = None,
        content_type: str = "image/jpeg",
    ) -> str:
        blob_name = self.image_blob_name(empire_id, story_id, page_number)
        blob = self.bucket.blob(blob_name)
        blob.upload_from_string(image_bytes, content_type=content_type)
        if self.settings.gcs_image_url_mode.strip().lower() == "proxy":
            return self.proxy_url_for_blob(blob_name)
        return await self.get_presigned_url(blob_name)

    def image_blob_name(
        self,
        empire_id: str,
        story_id: str,
        page_number: int | None = None,
    ) -> str:
        if page_number is None:
            return f"empire-covers/{empire_id}.jpg"
        return f"images/{empire_id}/{story_id}/page-{page_number}.jpg"

    def proxy_url_for_blob(self, blob_name: str) -> str:
        """Return a backend-served URL for an image blob.

        This avoids IAMCredentials signBlob requirements on Cloud Run while
        keeping the bucket private and public-access prevention enabled.
        """
        base_url = self.settings.backend_public_url.strip().rstrip("/")
        if not base_url:
            raise RuntimeError("BACKEND_PUBLIC_URL is required for proxy image URLs")
        if blob_name.startswith("images/"):
            parts = blob_name.split("/")
            if len(parts) == 4 and parts[3].startswith("page-"):
                page = parts[3].removeprefix("page-").removesuffix(".jpg")
                return (
                    f"{base_url}/api/v1/images/{quote(parts[1], safe='')}/"
                    f"{quote(parts[2], safe='')}/pages/{quote(page, safe='')}.jpg"
                )
        return f"{base_url}/api/v1/images/blob/{quote(blob_name, safe='')}"

    async def blob_exists(self, blob_name: str) -> bool:
        return bool(self.bucket.blob(blob_name).exists(self.client))

    async def download_blob(self, blob_name: str) -> tuple[bytes, str]:
        cached = self._blob_cache.get(blob_name)
        if cached is not None:
            self._blob_cache.move_to_end(blob_name)
            return cached

        def _download() -> tuple[bytes, str]:
            blob = self.bucket.blob(blob_name)
            try:
                data = blob.download_as_bytes()
            except NotFound:
                raise FileNotFoundError(blob_name) from None
            content_type = blob.content_type or "image/jpeg"
            return data, content_type

        result = await asyncio.to_thread(_download)
        if len(result[0]) <= 2 * 1024 * 1024:
            self._blob_cache[blob_name] = result
            self._blob_cache.move_to_end(blob_name)
            while len(self._blob_cache) > self._max_cached_blobs:
                self._blob_cache.popitem(last=False)
        return result

    async def get_presigned_url(
        self, blob_name: str, expiration: int = 60 * 60 * 24 * 7
    ) -> str:
        """Return a signed URL for the blob.

        Buckets with public-access prevention require signed URLs.
        Falls back to public_url only when the bucket is actually public.
        """
        blob = self.bucket.blob(blob_name)
        try:
            return str(
                blob.generate_signed_url(
                    version="v4",
                    expiration=timedelta(seconds=expiration),
                    method="GET",
                )
            )
        except Exception as e:
            if self.settings.gcs_signing_service_account:
                try:
                    credentials, _ = google.auth.default(
                        scopes=["https://www.googleapis.com/auth/cloud-platform"]
                    )
                    credentials.refresh(Request())
                    return str(
                        blob.generate_signed_url(
                            version="v4",
                            expiration=timedelta(seconds=expiration),
                            method="GET",
                            service_account_email=self.settings.gcs_signing_service_account,
                            access_token=credentials.token,
                        )
                    )
                except Exception as iam_error:
                    raise RuntimeError(
                        f"Could not generate signed URL for {blob_name} with "
                        f"{self.settings.gcs_signing_service_account}: {iam_error}"
                    ) from iam_error
            # If signed URL generation fails, public_url will 403 on
            # buckets with public-access prevention. Log and raise so
            # callers know the service account needs signing permission.
            raise RuntimeError(
                f"Could not generate signed URL for {blob_name}: {e}"
            ) from e

    async def _read_json(self, blob_name: str) -> dict[str, Any] | None:
        blob = self.bucket.blob(blob_name)
        try:
            raw = await asyncio.to_thread(blob.download_as_bytes)
        except NotFound:
            return None
        return cast(dict[str, Any], json.loads(raw))

    async def story_text(self, language: str, name: str) -> dict[str, Any] | None:
        """A story in another language, or with the name "index" every title in it."""
        folder = LOCAL_TEXT / language
        if folder.is_dir():
            return await asyncio.to_thread(_local_text, folder, name)
        return await self._read_json(f"text/{language}/{name}.json")

    async def story_audio(self, story_id: str) -> dict[str, dict[str, Any]]:
        """Timings and a playable address for each language a story is voiced in."""

        async def _track(language: str) -> dict[str, Any] | None:
            timings = await self._read_json(f"audio/{language}/{story_id}.json")
            if timings is None:
                return None
            # Straight from the bucket, which can serve the ranges that seeking needs.
            url = await self.get_presigned_url(f"audio/{language}/{timings['file']}")
            return {
                "url": url,
                "duration": timings["duration"],
                "starts": timings["starts"],
                "pages": timings.get("pages"),
            }

        tracks = await asyncio.gather(*(_track(lang) for lang in AUDIO_LANGUAGES))
        return {
            language: track
            for language, track in zip(AUDIO_LANGUAGES, tracks, strict=True)
            if track
        }

    async def delete_image(self, blob_name: str) -> None:
        self.bucket.blob(blob_name).delete()

    async def list_story_images(self, empire_id: str, story_id: str) -> list[str]:
        prefix = f"images/{empire_id}/{story_id}/"
        return [
            blob.name for blob in self.client.list_blobs(self.bucket, prefix=prefix)
        ]
