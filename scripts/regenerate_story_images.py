#!/usr/bin/env python3
# ruff: noqa: E402
"""Regenerate images for an existing story.

Examples:
    uv run --no-sync python scripts/regenerate_story_images.py STORY_ID --local-only
    uv run --no-sync python scripts/regenerate_story_images.py STORY_ID --dry-run
    uv run --no-sync python scripts/regenerate_story_images.py STORY_ID --manual-prompts-file prompts.json --local-only

The default page selection is first/middle/last, matching the story pipeline.
Use ``--local-only`` first so the generated images can be inspected before any
GCS or Firestore updates.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import textwrap
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from firebase_admin import firestore as firebase_firestore

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.config import get_settings
from app.models.page import Page
from app.pipeline.nodes import (
    _generate_character_sheet,
    _generate_one_image_prompt,
    _image_repair_prompt,
    _image_visual_qa_passes,
    _outline_page_by_number,
    _parse_json,
    _select_image_pages,
    _visual_anchors_for_page_state,
    _visual_qa_anchors_for_image_prompt,
    _visual_qa_generated_image,
)
from app.services.firestore import FirestoreService
from app.services.gemini_client import GeminiClient
from app.services.imagen_client import ImagenClient
from app.services.storage import StorageService


def _parse_pages(value: str | None) -> set[int] | None:
    if not value:
        return None
    pages: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        pages.add(int(part))
    return pages


def _load_manual_prompts(path: str | None) -> dict[int, str]:
    if not path:
        return {}
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("--manual-prompts-file must contain a JSON object")
    prompts: dict[int, str] = {}
    for key, value in raw.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Prompt for page {key!r} must be a non-empty string")
        prompts[int(key)] = value.strip()
    return prompts


def _local_output_dir(story_id: str, base: str) -> Path:
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    return PROJECT_ROOT / base / today / "images" / story_id


def _page_to_firestore(page: Page) -> dict[str, Any]:
    return page.to_firestore()


async def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate images for an existing story")
    parser.add_argument("story_id", help="Firestore story document ID")
    parser.add_argument("--dry-run", action="store_true", help="Generate prompts only")
    parser.add_argument("--local-only", action="store_true", help="Write images locally; do not upload or update Firestore")
    parser.add_argument("--force-all", action="store_true", help="Regenerate images for all pages")
    parser.add_argument("--pages", help="Comma-separated page numbers, e.g. 1,4,8")
    parser.add_argument("--manual-prompts-file", help="JSON object mapping page numbers to prompts")
    parser.add_argument("--state-file", help="Saved generation JSON with outline/pages for better prompt regeneration")
    parser.add_argument("--output-dir", default="scripts/output", help="Base directory for local image output")
    args = parser.parse_args()

    settings = get_settings()
    firestore = FirestoreService(settings)

    story = await firestore.get_story(args.story_id)
    if story is None:
        print(f"Story {args.story_id} not found in Firestore.")
        return 1

    empire = await firestore.get_empire(story.empire_id)
    if empire is None:
        print(f"Empire {story.empire_id} not found.")
        return 1

    state_data: dict[str, Any] = {}
    source_pages = list(story.pages)
    if args.state_file:
        state_path = Path(args.state_file)
        state_data = json.loads(state_path.read_text(encoding="utf-8"))
        if state_data.get("story_id") and state_data["story_id"] != story.id:
            print(f"State file story_id {state_data['story_id']} does not match {story.id}.")
            return 1
        if state_data.get("pages"):
            source_pages = [Page.model_validate(page) for page in state_data["pages"]]

    manual_prompts = _load_manual_prompts(args.manual_prompts_file)
    requested_pages = _parse_pages(args.pages)

    if requested_pages:
        image_pages = [page for page in source_pages if page.number in requested_pages]
    elif args.force_all:
        image_pages = list(source_pages)
    else:
        image_pages = _select_image_pages(source_pages)

    if not image_pages:
        print("No pages selected for image regeneration.")
        return 1

    print(f"Story:  {story.title}")
    print(f"Empire: {empire.name}")
    print(f"Pages:  {[page.number for page in image_pages]}")

    outline_raw = state_data.get("outline", getattr(story, "outline", "{}"))
    outline = _parse_json(outline_raw)
    outline_pages: list[Any] = []
    if isinstance(outline, dict):
        outline_pages = outline.get("pages", [])
    elif isinstance(outline, list):
        outline_pages = outline
    outline_by_page = _outline_page_by_number(outline_pages)

    needs_prompt_generation = any(page.number not in manual_prompts for page in image_pages)
    gemini: GeminiClient | None = None
    character_sheet: dict[str, str] = {}
    if needs_prompt_generation:
        gemini = GeminiClient(settings)
        character_sheet = await _generate_character_sheet(source_pages, empire, gemini, settings)
        if character_sheet:
            print(f"Character sheet: {list(character_sheet.keys())}")
        else:
            print("Character sheet: unavailable; prompt generation will use page context only.")
    else:
        print("Character sheet: skipped; all selected pages use manual prompts.")

    prompt_by_page: dict[int, str] = {}
    for page in image_pages:
        if page.number in manual_prompts:
            prompt = manual_prompts[page.number]
        else:
            if gemini is None:
                gemini = GeminiClient(settings)
            _, prompt = await _generate_one_image_prompt(
                page=page,
                empire=empire,
                gemini=gemini,
                settings=settings,
                outline_page=outline_by_page.get(page.number),
                character_sheet=character_sheet,
            )
        prompt_by_page[page.number] = prompt
        print(f"\n--- Page {page.number} Prompt ({len(prompt)} chars) ---")
        print(textwrap.indent(prompt[:900] + ("..." if len(prompt) > 900 else ""), "  "))

    if args.dry_run:
        print("\nDry run complete. No images generated or uploaded.")
        return 0

    imagen = ImagenClient(settings)
    storage = StorageService(settings)
    if gemini is None:
        gemini = GeminiClient(settings)
    out_dir = _local_output_dir(story.id, args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Use saved-state pages only for prompt context. Firestore updates must start
    # from the live story record so regenerating one image cannot drop already
    # attached images on other pages.
    updated_pages = list(story.pages) or list(source_pages)
    generated_urls: list[str] = []
    visual_state = {
        "outline": outline_raw,
        "story_bible": state_data.get("story_bible", getattr(story, "story_bible", {})),
    }

    for page in image_pages:
        prompt = prompt_by_page[page.number]
        print(f"\nGenerating page {page.number}...")
        required_visual_anchors = _visual_anchors_for_page_state(visual_state, page)
        reports: list[dict[str, Any]] = []
        image_bytes: bytes | None = None
        accepted_prompt = prompt

        for attempt in range(settings.image_visual_qa_max_retries + 1):
            image_prompt = prompt
            if attempt:
                image_prompt = _image_repair_prompt(prompt, reports, attempt)
            images = await imagen.generate_image(
                prompt=image_prompt,
                aspect_ratio="3:4",
                number_of_images=1,
            )
            candidate = images[0]
            rejected_path = out_dir / f"page-{page.number}.attempt-{attempt + 1}.jpg"
            rejected_path.write_bytes(candidate)
            visual_report = await _visual_qa_generated_image(
                page=page,
                image_bytes=candidate,
                image_prompt=image_prompt,
                required_visual_anchors=_visual_qa_anchors_for_image_prompt(
                    required_visual_anchors,
                    image_prompt,
                    attempt,
                ),
                gemini=gemini,
                settings=settings,
            )
            visual_report["attempt"] = attempt + 1
            reports.append(visual_report)
            report_path = out_dir / f"page-{page.number}.attempt-{attempt + 1}.visual-qa.json"
            report_path.write_text(json.dumps(visual_report, indent=2), encoding="utf-8")
            if _image_visual_qa_passes(
                visual_report,
                threshold=settings.image_visual_qa_threshold,
            ):
                image_bytes = candidate
                accepted_prompt = image_prompt
                print(
                    f"  visual QA accepted attempt {attempt + 1}: "
                    f"score={visual_report.get('overall_score')}"
                )
                break
            print(
                f"  visual QA rejected attempt {attempt + 1}: "
                f"score={visual_report.get('overall_score')} "
                f"issues={visual_report.get('issues', [])[:3]}"
            )

        if image_bytes is None:
            print(f"  failed visual QA for page {page.number}; not uploading.")
            await asyncio.sleep(2)
            continue

        image_path = out_dir / f"page-{page.number}.jpg"
        prompt_path = out_dir / f"page-{page.number}.prompt.txt"
        image_path.write_bytes(image_bytes)
        prompt_path.write_text(accepted_prompt, encoding="utf-8")
        print(f"  local: {image_path}")

        image_url: str | None = None
        if not args.local_only:
            image_url = await storage.upload_image(
                image_bytes=image_bytes,
                empire_id=story.empire_id,
                story_id=story.id,
                page_number=page.number,
                content_type="image/jpeg",
            )
            generated_urls.append(image_url)
            print(f"  uploaded: {image_url[:120]}...")

        for idx, existing in enumerate(updated_pages):
            if existing.number == page.number:
                updated_pages[idx] = Page(
                    number=existing.number,
                    content=existing.content,
                    word_count=existing.word_count,
                    image_url=image_url if image_url else existing.image_url,
                    image_placement="full-bleed",
                    image_prompt=accepted_prompt,
                    image_alt_text=f"Illustration for page {existing.number}",
                    image_description=existing.image_description,
                )
                break
        else:
            updated_pages.append(
                Page(
                    number=page.number,
                    content=page.content,
                    word_count=page.word_count,
                    image_url=image_url,
                    image_placement="full-bleed",
                    image_prompt=accepted_prompt,
                    image_alt_text=f"Illustration for page {page.number}",
                    image_description=page.image_description,
                )
            )

        await asyncio.sleep(2)

    if args.local_only:
        print("\nLocal-only generation complete. Inspect images before uploading.")
        return 0

    cover_image_url = next((page.image_url for page in updated_pages if page.image_url), None)
    await firestore.update_story(
        story.id,
        {
            "pages": [_page_to_firestore(page) for page in updated_pages],
            "cover_image_url": cover_image_url,
            "updated_at": firebase_firestore.SERVER_TIMESTAMP,
        },
    )

    print(f"\nDone. Uploaded {len(generated_urls)} images and updated Firestore.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
