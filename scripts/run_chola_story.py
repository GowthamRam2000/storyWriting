"""Generate a single Chola story and print the results."""

import asyncio
import json
import os
import sys

sys.path.insert(0, "/Users/gowthamram/PycharmProjects/story/backend")

from app.pipeline.generator import StoryGenerator


def _optional_int_env(name: str) -> int | None:
    value = os.getenv(name)
    if value is None or not value.strip():
        return None
    return int(value)


async def main() -> None:
    gen = StoryGenerator()
    print("=" * 60)
    print("GENERATING CHOLA STORY")
    print("=" * 60)

    result = await gen.generate(
        empire_id="chola-empire",
        target_age=14,
        genre_tags=["historical fiction", "adventure"],
        target_page_count=_optional_int_env("STORY_PAGE_COUNT"),
    )

    print("\n" + "=" * 60)
    print("GENERATION COMPLETE")
    print("=" * 60)
    print(f"Status:     {result.get('generation_status')}")
    print(f"Story ID:   {result.get('story_id')}")
    print(f"Title:      {result.get('title')}")
    print(f"Subtitle:   {result.get('subtitle')}")
    print(f"Summary:    {result.get('summary', '')[:200]}...")
    print(f"Pages:      {len(result.get('pages', []))}")

    # QA scores
    print("\n--- QA Scores ---")
    print(f"Historical: {result.get('historical_score', 'N/A')}")
    print(f"Tone:       {result.get('tone_score', 'N/A')}")
    print(f"Coherence:  {result.get('coherence_score', 'N/A')}")
    print(f"Weighted:   {result.get('qa_score', 'N/A')}")
    print(f"Passed:     {result.get('qa_passed')}")
    print(f"Revisions:  {result.get('revision_count', 0)}")

    # Image info
    print("\n--- Images ---")
    print(f"Prompts:    {len(result.get('image_prompts', []))}")
    print(f"URLs:       {len([u for u in result.get('image_urls', []) if u])}")

    # Print each page
    for page in result.get("pages", []):
        print(f"\n--- Page {page.number} ({page.word_count} words) ---")
        if page.image_url:
            print(f"  [IMAGE: {page.image_url[:60]}...]")
        print(page.content[:300] + ("..." if len(page.content) > 300 else ""))

    # Save full result to JSON
    output_path = "/Users/gowthamram/PycharmProjects/story/scripts/last_generation.json"
    try:
        serializable = {}
        for k, v in result.items():
            if k == "empire" and v is not None:
                serializable[k] = v.model_dump()
            elif k == "pages":
                serializable[k] = [p.model_dump() for p in v]
            elif k in (
                "historical_report",
                "tone_report",
                "coherence_report",
                "image_qa_report",
                "content_report",
            ):
                serializable[k] = v
            elif isinstance(v, (str, int, float, bool, list)):
                serializable[k] = v
            else:
                serializable[k] = str(v)
        with open(output_path, "w") as f:
            json.dump(serializable, f, indent=2, default=str)
        print(f"\nFull result saved to: {output_path}")
    except Exception as e:
        print(f"\nCould not save JSON: {e}")

    if result.get("error"):
        print(f"\nERROR: {result['error']}")


if __name__ == "__main__":
    asyncio.run(main())
