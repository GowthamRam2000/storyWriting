"""Test Ollama Cloud connectivity with configured models."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.config import get_settings
from app.services.ollama_client import OllamaClient


async def main() -> int:
    settings = get_settings()
    client = OllamaClient(settings)

    print("=" * 60)
    print(" Ollama Cloud Inference Test ")
    print("=" * 60)
    print(f"Base URL: {settings.ollama_cloud_base_url}")
    print()

    models_to_test = [
        (settings.story_writer_model, "Story writer"),
        (settings.flash_model, "Image prompt model"),
        (settings.qa_model, "QA model"),
    ]

    for model, desc in dict.fromkeys(models_to_test):
        print(f"Testing {desc}: {model}")
        try:
            response = await client.chat(
                model=model,
                messages=[{"role": "user", "content": "Say 'OK' and nothing else."}],
                temperature=0.1,
                max_tokens=10,
            )
            content = response.get("message", {}).get("content", "")
            print(f"  ✅ Response: {content.strip()[:50]}")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        print()

    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
