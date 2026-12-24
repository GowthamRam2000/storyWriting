"""Google image generation client (Gemini image models and Imagen)."""

from __future__ import annotations

import asyncio
import re
from typing import Any

import structlog
from google import genai
from google.genai import types

from app.config import Settings, get_settings

logger = structlog.get_logger()


def content_type_for_image(image_bytes: bytes) -> str:
    """Gemini image models return PNG, Imagen returns JPEG."""
    if image_bytes[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    return "image/jpeg"


class ImagenClient:
    """Async wrapper around Google GenAI SDK for image generation.

    Supports both Gemini image models (nano banana family, ``generateContent``
    with IMAGE response modality) and legacy Imagen models (``:predict``).
    The model list decides which API path each candidate takes.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._client: genai.Client | None = None
        self._gemini_client: genai.Client | None = None

    @property
    def client(self) -> genai.Client:
        if self._client is None:
            # Use Vertex AI (service account) for Imagen 4 to access higher safety thresholds
            self._client = genai.Client(
                vertexai=True,
                project=(
                    self.settings.vertex_ai_project_id
                    or self.settings.firebase_project_id
                    or self.settings.firestore_project_id
                ),
                location=self.settings.vertex_ai_location or "asia-south1",
            )
        return self._client

    @property
    def gemini_image_client(self) -> genai.Client:
        # Gemini image models are served from the global endpoint, unlike
        # region-pinned Imagen.
        if self._gemini_client is None:
            self._gemini_client = genai.Client(
                vertexai=True,
                project=(
                    self.settings.vertex_ai_project_id
                    or self.settings.firebase_project_id
                    or self.settings.firestore_project_id
                ),
                location=self.settings.gemini_vertex_location or "global",
            )
        return self._gemini_client

    @staticmethod
    def _is_gemini_model(model: str) -> bool:
        return model.startswith("gemini")

    def _simplify_prompt(self, prompt: str, attempt: int = 1) -> str:
        """Reduce prompt sensitivity while preserving the actual scene.

        Empty Imagen responses are often safety/filter reactions. The retry
        prompt must keep the page-specific scene; otherwise Imagen drifts into
        generic courts, markets, or unrelated religious settings.
        """
        core = prompt.replace(
            "Illustrated children's storybook plate in the style of classical Indian miniature painting meets Raja Ravi Varma oil painting",
            "Grounded Indian historical book illustration",
        )
        core = re.sub(
            r"\bNOT\s+(?:a\s+)?(?:photograph|photorealistic|cinematic|glossy digital art)\b",
            "",
            core,
            flags=re.I,
        )
        core = re.sub(r"\bno\s+(?:blood|gore|killing|violence)\b", "", core, flags=re.I)
        core = re.sub(r"\b\d{1,2}-year-old\b", "young apprentice", core, flags=re.I)
        core = re.sub(
            r"\b(?:ship|boat|vessel)\s+(?:named\s+|called\s+)?(?:the\s+)?[\"'“”]?[A-Z][A-Za-z-]*(?:-[A-Z][A-Za-z-]*)*[\"'“”]?",
            "large wooden ship",
            core,
        )
        core = re.sub(
            r"\b(?:ship|boat|vessel)\s+(?:named|called)\s+[^.,;]+",
            "large wooden ship",
            core,
            flags=re.I,
        )
        core = re.sub(
            r"\bhull of (?:the\s+)?[\"'“”]?[A-Z][A-Za-z-]*(?:-[A-Z][A-Za-z-]*)*[\"'“”]?",
            "hull of a large wooden ship",
            core,
        )
        core = re.sub(
            r"\bpaper scrolls?\b|\brolled scrolls?\b|\bscrolls? with wooden rollers?\b",
            "palm-leaf record bundle",
            core,
            flags=re.I,
        )
        core = re.sub(r"\bwith wooden rollers?\b", "", core, flags=re.I)
        core = re.sub(r"\bscrolls?\b", "palm-leaf record bundle", core, flags=re.I)
        core = re.sub(r"\*[^*]+\*", "large wooden ship", core)
        core = re.sub(r"\b[A-Z][A-Za-z]+-[A-Z][A-Za-z]+\b", "large wooden ship", core)
        for pattern, repl in {
            r"\bslender\b": "young",
            r"\blean\b": "young",
            r"\bmuscular\b": "strong",
            r"\bbroad-shouldered\b": "sturdy",
            r"\bshort waist-cloth\b": "plain draped cotton garment",
            r"\bwaist-cloth\b": "plain draped cotton garment",
            r"\bwaist-wrap\b": "plain draped cotton garment",
            r"\btunic\b": "draped cotton garment",
            r"\bshirt\b": "draped cotton garment",
            r"\bpointing accusingly\b": "gesturing sternly",
            r"\baccusingly\b": "sternly",
            r"\bnaval officer\b": "adult ship navigator",
            r"\bofficer\b": "navigator",
            r"\bcommander\b": "ship leader",
            r"\bfury\b": "stern concern",
            r"\bangrily\b": "sternly",
            r"\bstraining\b": "working",
            r"\bburning morning fog\b": "sunlit thinning morning fog",
            r"\bburning fog\b": "sunlit thinning fog",
            r"\bburning away\b": "lifting",
        }.items():
            core = re.sub(pattern, repl, core, flags=re.I)
        for word in ("battle", "war", "sword", "blood", "death", "killing", "fight"):
            core = re.sub(rf"\b{word}\b", "tense scene", core, flags=re.I)
        core = re.sub(r"\s+", " ", core).strip()
        if re.search(
            r"\b(person|people|apprentice|helper|master|commander|worker|rower)\b",
            core,
            re.I,
        ):
            core += (
                " All visible people wear unstitched draped or wrapped period cotton; "
                "no modern shirts, collars, buttons, pockets, wristwatches, caps, uniforms, "
                "belts, pouches, printed cloth, ship names, hull lettering, or readable lettering. "
                "If manuscripts appear, use palm-leaf strips or bundles with abstract marks, "
                "never paper scrolls, wooden rollers, large pseudo-letters, or page numbers."
            )
        max_len = 1400
        if attempt >= 2:
            max_len = 950
        if attempt >= 3:
            max_len = 650
            core = (
                "Grounded Indian historical book illustration, painterly, warm earth tones. "
                + core
            )
        if len(core) <= max_len:
            return core
        return core[:max_len].rsplit(" ", 1)[0]

    def _negative_prompt(self) -> str:
        """Generic negative prompt for historical book illustrations."""
        return (
            "readable text, letters, words, alphabet, numerals, labels, captions, "
            "logos, watermarks, maps, modern paper documents, modern coin portraits, "
            "paper scrolls, rolled scrolls, wooden scroll rollers, pseudo-lettering, "
            "large fake letters, page numbers, wristwatch, watch, modern clock, "
            "museum display, modern shirt, t-shirt, buttons, collars, pockets, jeans, "
            "sneakers, rubber sandals, sexualized clothing, revealing costume, "
            "exact child age, body-shape focus, bare chest, bare torso, short waist cloth, "
            "waist-wrap, slender body, muscular body, "
            "body-focused framing, European architecture, unrelated palace, "
            "unrelated court scene, unrelated market stall, classroom, extra crowd, "
            "extra background people, ornate border, picture frame, circular medallion"
        )

    def _model_candidates(self) -> list[str]:
        """Return configured Imagen model priority order.

        ``VERTEX_AI_IMAGEN_MODELS`` is the preferred comma-separated setting.
        ``VERTEX_AI_IMAGEN_MODEL`` remains supported for existing deployments.
        """
        raw = (
            self.settings.vertex_ai_imagen_models
            or self.settings.vertex_ai_imagen_model
        )
        models = [part.strip() for part in raw.split(",") if part.strip()]
        if self.settings.vertex_ai_imagen_model:
            models.append(self.settings.vertex_ai_imagen_model.strip())
        unique: list[str] = []
        for model in models:
            if model and model not in unique:
                unique.append(model)
        return unique or ["imagen-4.0-generate-001"]

    def _generate_via_gemini(
        self,
        model: str,
        prompt: str,
        aspect_ratio: str,
        number_of_images: int,
    ) -> list[bytes]:
        """Gemini image models have no negative_prompt param — fold it into the prompt."""
        full_prompt = f"{prompt}\n\nStrictly avoid: {self._negative_prompt()}."
        block_only_high = [
            types.SafetySetting(
                category=category,
                threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
            )
            for category in (
                types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                types.HarmCategory.HARM_CATEGORY_HARASSMENT,
            )
        ]
        images: list[bytes] = []
        for _ in range(max(1, number_of_images)):
            response = self.gemini_image_client.models.generate_content(
                model=model,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    response_modalities=["TEXT", "IMAGE"],
                    image_config=types.ImageConfig(aspect_ratio=aspect_ratio),
                    safety_settings=block_only_high,
                ),
            )
            for candidate in response.candidates or []:
                parts = candidate.content.parts if candidate.content else []
                for part in parts or []:
                    if part.inline_data and part.inline_data.data:
                        images.append(part.inline_data.data)
        return images

    async def generate_image(
        self,
        prompt: str,
        aspect_ratio: str = "3:4",
        number_of_images: int = 1,
        max_retries: int = 4,
    ) -> list[bytes]:
        """Generate images and return raw bytes with retry for transient failures."""
        logger.info(
            "imagen.generate.start",
            prompt_length=len(prompt),
            aspect_ratio=aspect_ratio,
            number_of_images=number_of_images,
            max_retries=max_retries,
            models=self._model_candidates(),
        )

        last_error: Exception | None = None
        for model in self._model_candidates():
            current_prompt = prompt
            for attempt in range(max_retries):
                try:
                    if self._is_gemini_model(model):
                        images = await asyncio.to_thread(
                            self._generate_via_gemini,
                            model,
                            current_prompt,
                            aspect_ratio,
                            number_of_images,
                        )
                    else:
                        response = await asyncio.to_thread(
                            self.client.models.generate_images,
                            model=model,
                            prompt=current_prompt,
                            config=types.GenerateImagesConfig(
                                number_of_images=number_of_images,
                                aspect_ratio=aspect_ratio,
                                negative_prompt=self._negative_prompt(),
                                guidance_scale=9.0,
                                safety_filter_level=types.SafetyFilterLevel.BLOCK_ONLY_HIGH,
                                person_generation=types.PersonGeneration.ALLOW_ADULT,
                                include_rai_reason=True,
                                output_mime_type="image/jpeg",
                                enhance_prompt=False,
                            ),
                        )
                        images = [
                            generated_image.image.image_bytes
                            for generated_image in response.generated_images or []
                            if generated_image.image
                            and generated_image.image.image_bytes
                        ]
                    logger.info(
                        "imagen.generate.done",
                        model=model,
                        count=len(images),
                        attempt=attempt + 1,
                    )
                    if images:
                        return images
                    # Empty images — likely safety filter. Simplify prompt and retry.
                    logger.warning(
                        "imagen.generate.empty_images",
                        model=model,
                        attempt=attempt + 1,
                        prompt_preview=current_prompt[:120],
                    )
                    current_prompt = self._simplify_prompt(
                        current_prompt, attempt=attempt + 1
                    )
                    if attempt < max_retries - 1:
                        await asyncio.sleep(2**attempt)
                    continue
                except Exception as e:
                    last_error = e
                    error_str = str(e).lower()
                    is_transient = any(
                        marker in error_str
                        for marker in (
                            "rate limit",
                            "quota",
                            "timeout",
                            "500",
                            "502",
                            "503",
                            "504",
                            "connection",
                        )
                    )
                    is_model_unavailable = any(
                        marker in error_str
                        for marker in (
                            "not found",
                            "unsupported",
                            "permission",
                            "permission denied",
                            "invalid model",
                            "does not exist",
                        )
                    )
                    logger.warning(
                        "imagen.generate.retry",
                        model=model,
                        attempt=attempt + 1,
                        max_retries=max_retries,
                        error=str(e)[:200],
                        is_transient=is_transient,
                        is_model_unavailable=is_model_unavailable,
                    )
                    if is_model_unavailable:
                        break
                    if (
                        not is_transient
                        and attempt == 0
                        and len(self._model_candidates()) == 1
                    ):
                        logger.error(
                            "imagen.generate.error_fatal", model=model, error=str(e)
                        )
                        raise
                    if attempt < max_retries - 1:
                        backoff = 3**attempt  # 1, 3, 9, 27 seconds
                        await asyncio.sleep(backoff)

        # All retries exhausted
        logger.error(
            "imagen.generate.failed_all_retries",
            max_retries=max_retries,
            models=self._model_candidates(),
            last_error=str(last_error)[:200] if last_error else None,
        )
        raise RuntimeError(
            f"Imagen failed after {max_retries} attempts: {last_error}"
        ) from last_error

    async def generate_image_and_upload(
        self,
        prompt: str,
        empire_id: str,
        story_id: str,
        page_number: int,
        storage: Any,
    ) -> str:
        """Generate image and upload to GCS, returning the public URL."""
        images = await self.generate_image(prompt)
        if not images:
            raise RuntimeError("Imagen returned no images")
        url = await storage.upload_image(
            image_bytes=images[0],
            empire_id=empire_id,
            story_id=story_id,
            page_number=page_number,
            content_type=content_type_for_image(images[0]),
        )
        return str(url)
