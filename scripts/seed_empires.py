"""Seed empires into Firestore from YAML fact sheets."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.config import get_settings
from app.models.empire import Empire
from app.services.firestore import FirestoreService


def load_empires() -> list[dict[str, object]]:
    sheets_dir = Path(__file__).resolve().parent / "empire_fact_sheets"
    empires: list[dict[str, object]] = []
    for sheet_path in sorted(sheets_dir.glob("*.yaml")):
        with open(sheet_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if isinstance(data, dict):
            empires.append(data)
    return empires


async def seed() -> None:
    settings = get_settings()
    firestore = FirestoreService(settings)

    empires = load_empires()
    print(f"Seeding {len(empires)} empires into Firestore...")
    for empire_data in empires:
        empire = Empire(**empire_data)
        # Merge-upsert: existing docs keep published_story_count, cover image,
        # and palette instead of being reset by a full overwrite.
        await firestore.upsert_empire_content(empire)
        print(f"  ✅ {empire.name}")

    print(f"\nDone — {len(empires)} empires seeded.")


if __name__ == "__main__":
    asyncio.run(seed())
