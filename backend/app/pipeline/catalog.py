"""Season-catalog wave planning: the commissioning-director agent.

A ``storyCatalog`` Firestore collection holds pre-planned story premises per
empire so generation jobs always have a queued, deduplicated assignment
instead of improvising a fresh premise on every attempt. This module plans
one "wave" of entries: it briefs a director model with everything already
spent (published stories + previously planned entries), then runs three
deterministic gates (title, story-engine fingerprint, embedding similarity)
before persisting the survivors.
"""

from __future__ import annotations

import uuid
from collections import Counter
from typing import Any

import structlog

from app.config import Settings, get_settings
from app.pipeline.nodes import (
    _existing_pattern_counts,
    _generate_text_model,
    _parse_json,
    _title_shape_label,
    _top_memory_values,
)
from app.pipeline.prompts import (
    CATALOG_DIRECTOR_SYSTEM,
    CATALOG_DIRECTOR_USER,
    FREE_EMOTIONAL_PALETTE,
    FREE_QUOTA_LINE,
    TINAI_EMOTIONAL_PALETTE,
    TINAI_QUOTA_LINE,
)
from app.pipeline.story_quality import fingerprint_for
from app.services.firestore import FirestoreService
from app.services.gemini_client import GeminiClient
from app.services.similarity import max_similarity

logger = structlog.get_logger()

# Sangam Tamil dynasties get the tinai-grounded emotional palette; every other
# empire gets the free-form palette.
SANGAM_TINAI_EMPIRES = {"chera-dynasty", "chola-empire", "pandya-dynasty"}


def _catalog_row_as_memory(entry: dict[str, Any]) -> dict[str, Any]:
    """Flatten a catalog entry's nested premise/story_engine into memory-row shape.

    Lets a planned-but-unwritten catalog entry participate in the same
    ``_top_memory_values``/``_existing_pattern_counts`` scanners used for
    published story memories.
    """
    premise = entry.get("premise")
    protagonist = premise.get("protagonist") if isinstance(premise, dict) else None
    story_engine = entry.get("story_engine")
    story_engine = story_engine if isinstance(story_engine, dict) else {}
    role = protagonist.get("role", "") if isinstance(protagonist, dict) else ""
    social_world = story_engine.get("social_world", "")
    return {
        "title": entry.get("title", ""),
        "protagonist_role": role,
        "main_setting": social_world,
        "social_world": social_world,
        "central_object": entry.get("distinctive_image_seed", ""),
        "main_object": entry.get("distinctive_image_seed", ""),
        "conflict_engine": story_engine.get("conflict_engine", ""),
        "conflict_type": story_engine.get("conflict_engine", ""),
        "resolution_mode": story_engine.get("resolution_mode", ""),
        "climax_mechanism": story_engine.get("resolution_mode", ""),
    }


def _memory_row_brief(row: dict[str, Any]) -> str:
    """Compact plain-text brief used only for coarse library-pattern scanning."""
    parts: list[str] = []
    for key in (
        "title",
        "protagonist_role",
        "main_setting",
        "central_object",
        "conflict_engine",
        "resolution_mode",
        "plot_summary",
    ):
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            parts.append(value.strip())
    return " | ".join(parts)


def _build_used_inventory(
    memories: list[dict[str, Any]], catalog_entries: list[dict[str, Any]]
) -> str:
    """Compact inventory text: used story-engine axes, patterns, and every existing title."""
    combined_rows = [*memories, *(_catalog_row_as_memory(e) for e in catalog_entries)]

    protagonist_roles = _top_memory_values(
        combined_rows, ("protagonist_role", "social_world"), limit=10
    )
    settings_used = _top_memory_values(
        combined_rows, ("main_setting", "social_world"), limit=10
    )
    central_objects = _top_memory_values(
        combined_rows, ("central_object", "main_object"), limit=10
    )
    conflict_engines = _top_memory_values(
        combined_rows, ("conflict_engine", "conflict_type"), limit=10
    )
    resolution_modes = _top_memory_values(
        combined_rows, ("resolution_mode", "climax_mechanism"), limit=10
    )

    briefs = [
        brief for brief in (_memory_row_brief(row) for row in combined_rows) if brief
    ]
    pattern_counts = _existing_pattern_counts(briefs)
    pattern_summary = (
        ", ".join(
            f"{label} ({count})" for label, count in pattern_counts.most_common(8)
        )
        or "(no dominant patterns yet)"
    )

    all_titles = sorted(
        {
            str(row.get("title", "")).strip()
            for row in [*memories, *catalog_entries]
            if str(row.get("title", "")).strip()
        }
    )
    titles_text = ", ".join(all_titles) if all_titles else "(none yet)"

    return (
        f"Protagonist roles used: {protagonist_roles}\n"
        f"Settings used: {settings_used}\n"
        f"Central objects used: {central_objects}\n"
        f"Conflict engines used: {conflict_engines}\n"
        f"Resolution modes used: {resolution_modes}\n"
        f"Overused library patterns: {pattern_summary}\n"
        f"ALL EXISTING TITLES ({len(all_titles)} total, published + planned) — "
        f"none may repeat:\n{titles_text}"
    )


def _repair_prompt(
    base_user_prompt: str, failed: list[tuple[dict[str, Any], str]]
) -> str:
    """Append a repair instruction naming each rejected entry and why."""
    lines = [
        base_user_prompt,
        "",
        f"REPAIR ROUND: {len(failed)} of your entries were rejected by deterministic "
        f"checks below. Replace ONLY these {len(failed)} entries with fresh premises "
        "that respect every quota above and avoid every collision listed here. Return "
        f'JSON with an "entries" array containing exactly {len(failed)} new '
        "replacement entries in the same shape as before.",
        "",
        "REJECTED ENTRIES:",
    ]
    for candidate, reason in failed:
        title = (
            candidate.get("title", "(untitled)")
            if isinstance(candidate, dict)
            else "(untitled)"
        )
        lines.append(f'- "{title}": {reason}')
    return "\n".join(lines)


class _WaveGates:
    """Mutable dedup state shared across the initial round and the repair round.

    Runs each candidate through three deterministic gates in order (title,
    fingerprint, embedding similarity) and accumulates accepted entries so
    later candidates in the same wave are also checked against earlier
    accepted ones.
    """

    def __init__(
        self,
        *,
        settings: Settings,
        gemini: GeminiClient,
        existing_titles: set[str],
        existing_fingerprints: dict[str, str],
        corpus_vectors: list[list[float]],
        corpus_titles: list[str],
        title_shape_quota: int,
    ) -> None:
        self.settings = settings
        self.gemini = gemini
        self.existing_titles = existing_titles
        self.existing_fingerprints = existing_fingerprints
        self.corpus_vectors = corpus_vectors
        self.corpus_titles = corpus_titles
        self.title_shape_quota = title_shape_quota
        self.accepted: list[dict[str, Any]] = []
        self.accepted_titles: set[str] = set()
        self.accepted_fingerprints: dict[str, str] = {}
        self.title_shape_counts: Counter[str] = Counter()

    async def run(self, candidates: list[Any]) -> list[tuple[dict[str, Any], str]]:
        """Batch-embed then gate every candidate. Returns the (candidate, reason) failures."""
        valid_candidates = [c for c in candidates if isinstance(c, dict)]
        failed: list[tuple[dict[str, Any], str]] = []
        if not valid_candidates:
            return failed

        texts = [
            f"{c.get('title', '')}\n{c.get('blurb', '')}" for c in valid_candidates
        ]
        try:
            vectors = await self.gemini.embed(texts)
        except Exception as e:
            logger.warning("catalog.embed_failed", error=str(e)[:300])
            vectors = []
        if len(vectors) != len(valid_candidates):
            vectors = (list(vectors) + [[] for _ in valid_candidates])[
                : len(valid_candidates)
            ]

        for candidate, vector in zip(valid_candidates, vectors, strict=True):
            reason = self._evaluate(candidate, vector)
            if reason:
                failed.append((candidate, reason))
        return failed

    def _evaluate(self, candidate: dict[str, Any], vector: list[float]) -> str | None:
        title = str(candidate.get("title", "")).strip()
        if not title:
            return "missing title"
        norm_title = title.casefold()
        if norm_title in self.existing_titles or norm_title in self.accepted_titles:
            return f"title collision with '{title}'"

        shape = _title_shape_label(title)
        if (
            shape == "the_x_of_the_y"
            and self.title_shape_counts[shape] + 1 > self.title_shape_quota
        ):
            return "title shape quota"

        premise = candidate.get("premise")
        protagonist = premise.get("protagonist") if isinstance(premise, dict) else None
        story_engine = candidate.get("story_engine")
        story_engine = story_engine if isinstance(story_engine, dict) else {}
        role = str(protagonist.get("role", "")) if isinstance(protagonist, dict) else ""
        conflict_engine = str(story_engine.get("conflict_engine", ""))
        resolution_mode = str(story_engine.get("resolution_mode", ""))
        fingerprint = fingerprint_for(role, conflict_engine, resolution_mode)
        colliding_title = self.existing_fingerprints.get(
            fingerprint
        ) or self.accepted_fingerprints.get(fingerprint)
        if colliding_title:
            return f"fingerprint collision with '{colliding_title}'"

        if vector:
            corpus = self.corpus_vectors + [
                a["embedding"] for a in self.accepted if a.get("embedding")
            ]
            corpus_titles = self.corpus_titles + [
                a.get("title", "") for a in self.accepted if a.get("embedding")
            ]
            score, idx = max_similarity(vector, corpus)
            if score >= self.settings.catalog_similarity_threshold:
                nearest = corpus_titles[idx] if 0 <= idx < len(corpus_titles) else "?"
                return f"too similar ({score:.2f}) to '{nearest}'"

        entry = dict(candidate)
        entry["fingerprint"] = fingerprint
        entry["embedding"] = vector
        self.accepted.append(entry)
        self.accepted_titles.add(norm_title)
        self.accepted_fingerprints[fingerprint] = title
        self.title_shape_counts[shape] += 1
        return None


async def plan_catalog_wave(
    empire_id: str,
    wave_size: int | None = None,
    *,
    target_age: int = 14,
    settings: Settings | None = None,
) -> list[dict[str, Any]]:
    """Plan and persist one season-catalog wave of premises for an empire."""
    settings = settings or get_settings()
    wave_size = wave_size or settings.catalog_wave_size
    firestore = FirestoreService(settings)

    empire = await firestore.get_empire(empire_id)
    if empire is None:
        raise ValueError(f"Empire '{empire_id}' not found")

    empire_memories = await firestore.list_story_memories_by_empire(
        empire_id, limit=settings.story_memory_limit_per_empire
    )
    global_memories = await firestore.list_story_memories(
        limit=settings.catalog_memory_scan_limit
    )
    by_key: dict[str, dict[str, Any]] = {}
    for memory in [*empire_memories, *global_memories]:
        key = str(memory.get("story_id") or memory.get("id") or len(by_key))
        by_key[key] = memory
    memories = list(by_key.values())

    catalog_entries = await firestore.list_catalog_entries(
        limit=settings.catalog_memory_scan_limit
    )

    used_inventory = _build_used_inventory(memories, catalog_entries)

    if empire_id in SANGAM_TINAI_EMPIRES:
        emotional_palette = TINAI_EMOTIONAL_PALETTE
        emotional_quota_line = TINAI_QUOTA_LINE
    else:
        emotional_palette = FREE_EMOTIONAL_PALETTE
        emotional_quota_line = FREE_QUOTA_LINE

    title_shape_quota = max(1, wave_size // 4)
    shape_quota = max(2, wave_size // 5)

    user_prompt = CATALOG_DIRECTOR_USER.format(
        wave_size=wave_size,
        empire_name=empire.name,
        time_period=empire.time_period,
        region=empire.region,
        overview=empire.overview,
        period_context=empire.period_context or "(not documented)",
        settings_menu=", ".join(empire.settings_menu)
        if empire.settings_menu
        else "(none listed)",
        target_age=target_age,
        emotional_palette=emotional_palette,
        emotional_quota_line=emotional_quota_line,
        used_inventory=used_inventory,
        title_shape_quota=title_shape_quota,
        shape_quota=shape_quota,
    )

    raw = await _generate_text_model(
        settings=settings,
        model=settings.director_model,
        system_prompt=CATALOG_DIRECTOR_SYSTEM,
        user_prompt=user_prompt,
        temperature=settings.director_temperature,
        max_tokens=settings.director_max_tokens,
        thinking_budget=settings.director_thinking_budget,
        think=settings.director_think,
        response_mime_type="application/json",
    )
    parsed = _parse_json(raw)
    entries = parsed.get("entries", []) if isinstance(parsed, dict) else []
    if not isinstance(entries, list):
        entries = []

    existing_titles: set[str] = set()
    existing_fingerprints: dict[str, str] = {}
    corpus_vectors: list[list[float]] = []
    corpus_titles: list[str] = []
    for row in [*memories, *catalog_entries]:
        if not isinstance(row, dict):
            continue
        title = str(row.get("title", "")).strip()
        if title:
            existing_titles.add(title.casefold())
        fingerprint = row.get("fingerprint")
        if isinstance(fingerprint, str) and fingerprint and title:
            existing_fingerprints.setdefault(fingerprint, title)
        vector = row.get("embedding")
        if isinstance(vector, list) and vector:
            corpus_vectors.append(vector)
            corpus_titles.append(title or "(untitled)")

    gemini = GeminiClient(settings)
    gates = _WaveGates(
        settings=settings,
        gemini=gemini,
        existing_titles=existing_titles,
        existing_fingerprints=existing_fingerprints,
        corpus_vectors=corpus_vectors,
        corpus_titles=corpus_titles,
        title_shape_quota=title_shape_quota,
    )
    failed = await gates.run(entries)

    if failed:
        try:
            repair_raw = await _generate_text_model(
                settings=settings,
                model=settings.director_model,
                system_prompt=CATALOG_DIRECTOR_SYSTEM,
                user_prompt=_repair_prompt(user_prompt, failed),
                temperature=settings.director_temperature,
                max_tokens=settings.director_max_tokens,
                thinking_budget=settings.director_thinking_budget,
                think=settings.director_think,
                response_mime_type="application/json",
            )
            repair_parsed = _parse_json(repair_raw)
            repair_entries = (
                repair_parsed.get("entries", [])
                if isinstance(repair_parsed, dict)
                else []
            )
            if not isinstance(repair_entries, list):
                repair_entries = []
        except Exception as e:
            logger.warning(
                "catalog.repair_call_failed", empire_id=empire_id, error=str(e)[:300]
            )
            repair_entries = []
        failed = await gates.run(repair_entries)

    accepted = gates.accepted
    if failed:
        logger.info(
            "catalog.entries_dropped",
            empire_id=empire_id,
            dropped=len(failed),
            reasons=[reason for _candidate, reason in failed][:10],
        )

    if len(accepted) < settings.catalog_min_wave_size:
        logger.warning(
            "catalog.wave_short",
            empire_id=empire_id,
            accepted=len(accepted),
            min_wave_size=settings.catalog_min_wave_size,
            wave_size=wave_size,
        )

    wave_id = str(uuid.uuid4())
    for entry in accepted:
        entry["id"] = str(uuid.uuid4())
        entry["wave_id"] = wave_id
        entry["empire_id"] = empire_id
        entry["status"] = "planned"
        entry["directive_attempts"] = 0
        entry["consumed_by_story_id"] = None

    await firestore.create_catalog_entries(accepted)

    logger.info(
        "catalog.wave_planned",
        empire_id=empire_id,
        wave_id=wave_id,
        requested=wave_size,
        accepted=len(accepted),
        dropped=len(failed),
    )
    return accepted
