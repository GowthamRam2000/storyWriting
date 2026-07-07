from __future__ import annotations

import asyncio
import json
import os
import re
import uuid
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import structlog

from app.config import Settings, get_settings
from app.models.page import Page
from app.models.story import QaReport, Story
from app.pipeline.prompts import (
    ADVERSARIAL_EDITOR_SYSTEM,
    ADVERSARIAL_EDITOR_USER,
    ADVERSARIAL_REPAIR_SYSTEM,
    ADVERSARIAL_REPAIR_USER,
    AI_PROSE_PASS_SYSTEM,
    AI_PROSE_PASS_USER,
    IMAGE_PROMPT_SYSTEM,
    IMAGE_PROMPT_USER,
    IMAGE_QA_SYSTEM,
    IMAGE_QA_USER,
    IMAGE_VISUAL_QA_SYSTEM,
    IMAGE_VISUAL_QA_USER,
    LINE_EDIT_SYSTEM,
    LINE_EDIT_USER,
    OUTLINE_CHILDREN_EDITOR_SYSTEM,
    OUTLINE_HISTORIAN_SYSTEM,
    OUTLINE_PLOT_ARCHITECT_SYSTEM,
    OUTLINE_REPAIR_SYSTEM,
    OUTLINE_REPAIR_USER,
    OUTLINE_REVIEW_USER,
    OUTLINE_UNIQUENESS_SYSTEM,
    QA_COHERENCE_SYSTEM,
    QA_COHERENCE_USER,
    QA_CONTINUITY_SYSTEM,
    QA_CONTINUITY_USER,
    QA_HISTORICAL_SYSTEM,
    QA_HISTORICAL_USER,
    QA_LITERARY_SYSTEM,
    QA_LITERARY_USER,
    QA_TONE_SYSTEM,
    QA_TONE_USER,
    STORY_DOCTOR_SYSTEM,
    STORY_DOCTOR_USER,
    STORY_MEMORY_SYSTEM,
    STORY_MEMORY_USER,
    STORY_OUTLINE_PROMPT,
    STORY_PAGE_PROMPT,
    STORY_PAGE_SYSTEM,
    STORY_WRITER_SYSTEM,
)
from app.pipeline.state import StoryState
from app.pipeline.story_quality import (
    find_ai_prose_issues,
    find_awkward_generated_diction,
    find_dialogue_tag_tics,
    find_explanation_density_issues,
    find_modern_voice_issues,
    find_repeated_phrases,
    find_repeated_story_engine,
    find_stock_idioms,
    find_teen_clarity_issues,
    find_youth_authority_reward,
)
from app.services.firestore import FirestoreService
from app.services.gemini_client import GeminiClient
from app.services.imagen_client import ImagenClient, content_type_for_image
from app.services.llm_client import StoryLLMClient, is_gemini_model
from app.services.ollama_client import OllamaClient
from app.services.storage import StorageService

logger = structlog.get_logger()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_BANNED_AI_PHRASES = (
    # Classic AI cliches
    "tapestry", "rich tapestry", "woven tapestry",
    "delve into", "diving into",
    "embark on a journey", "journey unfolds",
    "in the heart of", "at the heart of",
    "nestled among", "nestled in",
    "bustling", "vibrant",
    "testament to", "a testament",
    "beacons of", "beacon of hope",
    "resilience", "resilient spirit",
    "luminous", "luminescent",
    "realm", "mystical realm",
    "poignant", "poignantly",
    "symphony of", "cascade of",
    "moreover", "furthermore", "additionally",
    "in conclusion", "in summary",
    "it's important to note", "it's worth noting",
    "as we journey", "as we navigate", "as we explore",
    "undoubtedly", "undeniably",
    "whimsical", "metropolis", "ever-changing landscape",
    "remember that", "keep in mind", "let's explore", "let's dive",
    # Abstract poetic metaphors (AI loves these)
    "smelled of patience", "smelt of patience",
    "cracked with a sigh", "cracked, not with a crash",
    "hardened into something usable", "hardened into something",
    "the weight of the record", "weight of the record",
    "the X changed", "the silence changed", "the air changed",
    "the truth would be hard", "the truth would be cold",
    "the honor was not in", "the title was merely",
    "etched in metal", "etched in copper", "etched in stone",
    "the water would take", "the river did not care",
    "a quiet sigh", "a quiet breath",
    "merely a handle", "merely a title",
    # Overused thematic closers
    "the record that kept", "the record that gave",
    "he walked beside them", "she walked beside them",
    "not just copying words", "not just copying",
    "not just a copier", "not just an apprentice",
)

_WEAK_OPENING_PHRASES = (
    "once upon a time", "long ago", "this is a story",
    "our story begins", "in the ancient", "in a land",
)

_LOW_PLAUSIBILITY_TERMS = (
    "deck plates", "ice", "leviathan", "dragon", "demon",
    "giant shadow", "monster", "mystical", "enchanted",
)

_PERIOD_VOICE_REPLACEMENTS = (
    (r"\bindigofera\s+tinctoria\b", "neela-amari"),
    (r"\bturbinella\s+pyrum\b", "sacred chank shell"),
    (r"\brubia\s+cordifolia\b", "madder root"),
    (r"\bacacia\s+nilotica\b", "karuvelam bark"),
    (r"\bcomplex organic chemistry\b", "plant craft"),
    (r"\borganic chemistry\b", "plant craft"),
    (r"\bkitchen science\b", "kitchen craft"),
    (r"\bscientific\b", "careful"),
    (r"\bscience\b", "craft"),
    (r"\bacoustic resonance\b", "clear shell-ring"),
    (r"\bacoustic purity\b", "clear shell-ring"),
    (r"\bacoustics?\b", "sound"),
    (r"\bresonance\b", "ring"),
    (r"\bphysics\b", "craft logic"),
    (r"\bcalcium\b", "shell-lime"),
    (r"\btemperature\b", "heat"),
    (r"\bcaustic\b", "stinging"),
    (r"\bcapillary suction\b", "drawing pull"),
    (r"\bcapillary action\b", "drawing pull"),
    (r"\bcapillary\b", "drawing"),
    (r"\bmicroscopic chambers?\b", "tiny thirsty spaces"),
    (r"\bmicroscopic\b", "tiny"),
    (r"\bthermal poultices?\b", "warming poultices"),
    (r"\bthermal\b", "warming"),
    (r"\blipids?\b", "oils"),
    (r"\bmigrates?\b", "moves"),
    (r"\bmigrated\b", "moved"),
    (r"\bmigrating\b", "moving"),
    (r"\bnon-destructive\b", "gentle"),
    (r"\bchemical reactions?\b", "visible changes"),
    (r"\bchemical processes?\b", "craft processes"),
    (r"\bchemical\b", "craft"),
    (r"\bchemistry\b", "craft knowledge"),
    (r"\borganic indicators?\b", "flower tests"),
    (r"\breagents?\b", "testing jars"),
    (r"\bacidic\b", "sour"),
    (r"\bacids?\b", "sour juices"),
    (r"\balkaline\b", "ash-water"),
    (r"\bneutralized\b", "settled"),
    (r"\bneutralizes\b", "settles"),
    (r"\bneutralize\b", "settle"),
    (r"\bneutralizing\b", "settling"),
    (r"\btoxins?\b", "poison"),
    (r"\btoxic\b", "poisonous"),
    (r"\barsenic\b", "dangerous mineral powder"),
    (r"\bantiseptic\b", "healing"),
    (r"\bdecomposes?\b", "spoils"),
    (r"\bnaturalists?\b", "herb-keepers"),
    (r"\breacting to\b", "answering"),
)

_PERIOD_VOICE_PATTERNS = (
    (r"\bindigofera\s+tinctoria\b", "Latin/scientific taxonomy"),
    (r"\bturbinella\s+pyrum\b", "Latin/scientific taxonomy"),
    (r"\brubia\s+cordifolia\b", "Latin/scientific taxonomy"),
    (r"\bacacia\s+nilotica\b", "Latin/scientific taxonomy"),
    (r"\bcomplex organic chemistry\b", "modern chemistry framing"),
    (r"\borganic chemistry\b", "modern chemistry framing"),
    (r"\bkitchen science\b", "modern science framing"),
    (r"\bscience\b", "modern science vocabulary"),
    (r"\bscientific\b", "modern science vocabulary"),
    (r"\bacoustic(?:s| resonance| purity)?\b", "modern sound-science vocabulary"),
    (r"\bresonance\b", "modern sound-science vocabulary"),
    (r"\bphysics\b", "modern physics vocabulary"),
    (r"\bcalcium\b", "modern mineral vocabulary"),
    (r"\btemperature\b", "modern measurement vocabulary"),
    (r"\bcaustic\b", "modern chemistry vocabulary"),
    (r"\bcapillary\b", "modern physics vocabulary"),
    (r"\bmicroscopic\b", "modern scale vocabulary"),
    (r"\bthermal\b", "modern technical vocabulary"),
    (r"\blipids?\b", "modern biochemistry vocabulary"),
    (r"\bmigrat(?:e|es|ed|ing|ion)\b", "modern process vocabulary"),
    (r"\bnon-destructive\b", "modern conservation vocabulary"),
    (r"\bchemistry\b", "modern chemistry vocabulary"),
    (r"\bchemical(?:ly)?\b", "modern chemistry vocabulary"),
    (r"\borganic indicators?\b", "modern lab-test vocabulary"),
    (r"\breagents?\b", "modern lab-test vocabulary"),
    (r"\bacid(?:ic|s)?\b", "modern acid/alkali framing"),
    (r"\balkaline\b", "modern acid/alkali framing"),
    (r"\bneutraliz(?:e|es|ed|ing)\b", "modern acid/alkali framing"),
    (r"\btoxins?\b", "clinical poison vocabulary"),
    (r"\btoxic\b", "clinical poison vocabulary"),
    (r"\barsenic\b", "over-specific poison vocabulary"),
    (r"\bantiseptic\b", "modern medical vocabulary"),
    (r"\bdecompos(?:e|es|ed|ing)\b", "modern scientific process vocabulary"),
)

_YOUTH_AUTHORITY_PATTERNS = (
    (
        r"\b(?:appointed|named|made)\b[^.!?]{0,120}\b"
        r"(?:official|chief|head|guardian|commander|master)\b",
        "child receives adult official authority too suddenly",
    ),
    (
        r"\bfrom this day forth\b[^.!?]{0,180}\b"
        r"(?:guardian|commander|master|chief|official)\b",
        "royal decree grants implausibly broad authority to a child",
    ),
    (
        r"\bno hand\b[^.!?]{0,160}\bwithout (?:his|her|their) counsel\b",
        "child gets veto power over adult institutions",
    ),
)

_DOMAIN_CONTAMINATION_RULES = (
    (
        "dye/textile trade",
        ("dye", "dyer", "textile", "indigo", "vat"),
        r"\b(?:dyer'?s?|dye-master|dye\s+vat|indigo\s+vat|textile\s+quarter)\b",
    ),
    (
        "ship/navigation trade",
        ("ship", "sail", "harbor", "port", "boat", "navigation", "navigator"),
        r"\b(?:shipwright|navigator|shipyard|sailor'?s?|keel|hull|reef-channel)\b",
    ),
    (
        "metal/forge trade",
        ("metal", "bronze", "iron", "forge", "smith", "crucible"),
        r"\b(?:smithy|blacksmith|crucible|forge-master|bronze-caster)\b",
    ),
)

_UNSAFE_PROOF_PATTERNS = (
    (
        r"\b(?:swallow|swallowed|eat|eats|ate|taste|tastes|tasted|lick|licks|"
        r"licked|drink|drinks|drank)\b[^.!?]{0,100}\b"
        r"(?:dye|paste|pigment|poison|mineral|powder|metal|ash-water|ash water)\b",
        "child proves safety by tasting or swallowing craft material",
    ),
    (
        r"\b(?:dye|paste|pigment|poison|mineral|powder|metal|ash-water|ash water)\b"
        r"[^.!?]{0,100}\b(?:swallow|swallowed|eat|eats|ate|taste|tastes|"
        r"tasted|lick|licks|licked|drink|drinks|drank)\b",
        "child proves safety by tasting or swallowing craft material",
    ),
    (
        r"\b(?:bee|bees|bird|birds|animal|animals)\b[^.!?]{0,100}\b"
        r"(?:test|tests|tested|prove|proves|proved|purity|poison|poisoned|dye)\b",
        "invented animal purity test",
    ),
)

_OTHER_DYNASTIC_PERSON_NAMES = {
    "cholan", "pandyan", "cheran", "pallavan", "mauryan", "guptan",
    "rashtrakutan", "satavahanan", "hoysalan", "kakatiyan", "marathan",
    "mughal", "sultan", "rajput", "sikh",
}

_TAMIL_FAMOUS_LITERARY_NAMES = {
    "kannagi",
    "kovalan",
    "madhavi",
    "manimekalai",
}

_STACKED_FAKE_HOOK_TERMS = (
    "shadow in the water", "shadow rose",
    "mist was moving wrong", "mist curled unnaturally",
    "did not belong to our fleet", "far too large to be a wave",
)

_STOP_WORDS = frozenset({
    "this", "that", "with", "from", "they", "them", "their",
    "have", "been", "were", "when", "where", "what", "which",
    "about", "into", "over", "after", "before", "between",
    "there", "would", "could", "should", "will", "also",
    "then", "than", "just", "like", "some", "more", "very",
    "only", "other", "each", "every", "first", "last",
})

# ---------------------------------------------------------------------------
# Dynamic empire-specific anachronism helpers
# ---------------------------------------------------------------------------

def _get_empire_anachronism_replacements(empire: Any) -> list[tuple[str, str]]:
    """Return era-specific regex replacements based on empire time period.

    Parses rough date ranges from the time_period string and returns
    anachronistic terms that must not appear in prose for that era.
    """
    time_period = ""
    descriptor_parts: list[str] = []
    if hasattr(empire, "time_period"):
        time_period = str(empire.time_period).lower()
        descriptor_parts.extend([
            str(getattr(empire, "id", "")),
            str(getattr(empire, "name", "")),
            str(getattr(empire, "region", "")),
            " ".join(str(t) for t in getattr(empire, "tags", []) or []),
        ])
    elif isinstance(empire, dict):
        time_period = str(empire.get("time_period", "")).lower()
        descriptor_parts.extend([
            str(empire.get("id", "")),
            str(empire.get("name", "")),
            str(empire.get("region", "")),
            " ".join(str(t) for t in empire.get("tags", []) or []),
        ])
    descriptor = " ".join([time_period, *descriptor_parts]).lower()

    # Base replacements for ALL premodern Indian empires
    base = [
        (r"\bacid (?:bit|etch|burn|cut)\b", "stylus cut"),
        (r"\bchemical (?:reaction|process|mix)\b", "mixing"),
        (r"\bdegrees? celsius\b", "caster's heat"),
        (r"\bdegrees? fahrenheit\b", "caster's heat"),
        (r"\bover a thousand degrees\b", "white-hot"),
        (r"\b[0-9,]+ degrees\b", "white-hot"),
        (r"\bgas pockets?\b", "trapped air"),
        (r"\bethan(?:ol|e)\b", "spirit"),
        (r"\betching\b", "cutting"),
        (r"\bmagnifying glass\b", "sharp eyes"),
        (r"\btelescope\b", "far-seeing eye"),
        (r"\bclockwork\b", "gearwork"),
        (r"\bmicroscope\b", "fine lens"),
        (r"\bphotograph\b", "painting"),
        (r"\bprinting press\b", "scribe's hand"),
    ]

    # Pre-Islamic / ancient India (before ~1200 CE)
    if any(k in descriptor for k in ("bce", "bc", "ancient", "maurya", "gupta", "satavahana", "chola", "pandya", "chera", "pallava", "rashtrakuta", "hoysala", "kakatiya")):
        base.extend([
            (r"\bgunpowder\b", "fire"),
            (r"\bstirrup\b", "foot loop"),
            (r"\bgrantha script\b", "Tamil script"),
            (r"\bgrantha characters\b", "Tamil letters"),
            (r"\bgrantha\b", "regional script"),
            (r"\bsultan\b", "king"),
            (r"\bshaikh\b", "elder"),
            (r"\bmasjid\b", "shrine"),
            (r"\bpaper\b", "palm leaf"),
            (r"\bmosque\b", "temple"),
        ])

    # South Indian/Tamil stories often get a modern pan-Indian "-ji" honorific
    # from the model. Strip it unless a northern/early modern context supports it.
    if any(k in descriptor for k in ("south india", "tamil", "chola", "pandya", "chera", "pallava", "hoysala", "kakatiya", "vijayanagara")):
        base.append((r"\b([A-Z][A-Za-z]+)-ji\b", r"\1"))

    # Pre-Mughal medieval (before ~1526)
    if any(k in time_period for k in ("bce", "bc", "ancient", "medieval", "delhi sultanate", "vijayanagara", "bahmani", "rajput")):
        base.extend([
            (r"\barquebus\b", "fire lance"),
            (r"\bmusket\b", "matchlock"),
            (r"\bcanon\b", "great gun"),
            (r"\bcompass\b", "lodestone"),
            (r"\bwindmill\b", "water wheel"),
        ])

    # Pre-colonial (before ~1757)
    if any(k in time_period for k in ("bce", "bc", "ancient", "medieval", "mughal", "maratha", "sikh", "mysore")):
        base.extend([
            (r"\bsteam engine\b", "furnace"),
            (r"\btelegraph\b", "messenger"),
            (r"\bphotography\b", "portrait"),
            (r"\brailway\b", "cart road"),
        ])

    return base


def _get_empire_anachronism_list(empire: Any) -> list[str]:
    """Return a human-readable list of forbidden anachronistic terms for prompts."""
    replacements = _get_empire_anachronism_replacements(empire)
    terms: list[str] = []
    for pattern, _ in replacements:
        # crude extraction: drop regex syntax
        clean = pattern.replace(r"\b", "").replace("(?:", "").replace(")", "").replace("|", " / ")
        if clean not in terms:
            terms.append(clean)
    return terms


def _period_voice_hits(text: str) -> list[str]:
    """Return modern science/lab phrases that should be translated into period voice."""
    lower = text.lower()
    hits: list[str] = []
    seen: set[str] = set()
    for pattern, label in _PERIOD_VOICE_PATTERNS:
        if re.search(pattern, lower) and label not in seen:
            hits.append(label)
            seen.add(label)
    return hits


def _unsafe_proof_hits(text: str) -> list[str]:
    """Return child-safety or plausibility issues in demonstration/proof scenes."""
    lower = text.lower()
    hits: list[str] = []
    seen: set[str] = set()
    for pattern, label in _UNSAFE_PROOF_PATTERNS:
        if re.search(pattern, lower) and label not in seen:
            hits.append(label)
            seen.add(label)
    return hits


def _youth_authority_hits(text: str) -> list[str]:
    """Return implausible child-promotion patterns."""
    lower = text.lower()
    hits: list[str] = []
    seen: set[str] = set()
    for pattern, label in _YOUTH_AUTHORITY_PATTERNS:
        if re.search(pattern, lower) and label not in seen:
            hits.append(label)
            seen.add(label)
    return hits


def _domain_contamination_hits(
    content: str,
    story_bible: dict[str, Any] | None,
) -> list[str]:
    """Catch obvious story-engine leakage from a different trade/world."""
    if not story_bible:
        return []
    lower = content.lower()
    bible_text = json.dumps(story_bible, ensure_ascii=False).lower()
    hits: list[str] = []
    for label, expected_terms, pattern in _DOMAIN_CONTAMINATION_RULES:
        if any(term in bible_text for term in expected_terms):
            continue
        if re.search(pattern, lower):
            hits.append(label)
    return hits


def _dynastic_name_conflicts(data: dict[str, Any], empire: Any | None) -> list[str]:
    """Flag major invented character names that read like another dynasty.

    This only checks name-like fields, not historical anchors. A story may
    mention a neighboring dynasty when historically plausible, but a major
    invented person named "Cholan" in a Pandya story reads like a dynastic label.
    """
    if empire is None:
        return []

    current = " ".join(
        str(part).lower()
        for part in (
            getattr(empire, "id", ""),
            getattr(empire, "name", ""),
            getattr(empire, "name_native", "") or "",
        )
    )
    allowed_roots = {
        token
        for token in ("chola", "pandya", "chera", "pallava", "maurya", "gupta",
                      "rashtrakuta", "satavahana", "hoysala", "kakatiya",
                      "maratha", "mughal", "sultan", "rajput", "sikh")
        if token in current
    }

    story_bible = data.get("story_bible", {})
    if not isinstance(story_bible, dict):
        return []

    candidates: list[str] = []
    protagonist = story_bible.get("protagonist", {})
    if isinstance(protagonist, dict) and protagonist.get("name"):
        candidates.append(str(protagonist["name"]))
    entities = story_bible.get("named_entities", {})
    if isinstance(entities, dict):
        for value in entities.values():
            if isinstance(value, str):
                candidates.append(value)
            elif isinstance(value, list):
                candidates.extend(str(item) for item in value if item)

    conflicts: list[str] = []
    root_aliases = {
        "cholan": "chola",
        "pandyan": "pandya",
        "cheran": "chera",
        "pallavan": "pallava",
        "mauryan": "maurya",
        "guptan": "gupta",
        "rashtrakutan": "rashtrakuta",
        "satavahanan": "satavahana",
        "hoysalan": "hoysala",
        "kakatiyan": "kakatiya",
        "marathan": "maratha",
        "mughal": "mughal",
        "sultan": "sultan",
        "rajput": "rajput",
        "sikh": "sikh",
    }

    for candidate in candidates:
        tokens = [t.lower() for t in re.findall(r"[A-Za-z]+", candidate)]
        if not tokens:
            continue
        first = tokens[0]
        root = root_aliases.get(first, first.removesuffix("n"))
        if first in _OTHER_DYNASTIC_PERSON_NAMES and root not in allowed_roots:
            conflicts.append(candidate)
    return conflicts


def _famous_literary_name_conflicts(data: dict[str, Any], empire: Any | None) -> list[str]:
    """Flag high-confidence famous literary names used as ordinary characters."""
    if empire is None:
        return []

    if isinstance(empire, dict):
        context_parts = [
            empire.get("id", ""),
            empire.get("name", ""),
            empire.get("name_native", ""),
            empire.get("region", ""),
            " ".join(str(tag) for tag in empire.get("tags", []) or []),
        ]
    else:
        context_parts = [
            getattr(empire, "id", ""),
            getattr(empire, "name", ""),
            getattr(empire, "name_native", "") or "",
            getattr(empire, "region", ""),
            " ".join(str(tag) for tag in getattr(empire, "tags", []) or []),
        ]
    context = " ".join(str(part) for part in context_parts).lower()
    is_tamil_or_south = any(
        marker in context
        for marker in ("tamil", "south india", "pandya", "chola", "chera", "pallava")
    )
    if not is_tamil_or_south:
        return []

    story_bible = data.get("story_bible", {})
    if not isinstance(story_bible, dict):
        return []

    candidates: list[str] = []
    protagonist = story_bible.get("protagonist", {})
    if isinstance(protagonist, dict) and protagonist.get("name"):
        candidates.append(str(protagonist["name"]))

    entities = story_bible.get("named_entities", {})
    if isinstance(entities, dict):
        for value in entities.values():
            if isinstance(value, str):
                candidates.append(value)
            elif isinstance(value, list):
                candidates.extend(str(item) for item in value if item)

    relationships = story_bible.get("important_relationships", [])
    if isinstance(relationships, list):
        for relationship in relationships:
            candidates.extend(re.findall(r"\b[A-Z][A-Za-z]{2,}\b", str(relationship)))
    elif isinstance(relationships, str):
        candidates.extend(re.findall(r"\b[A-Z][A-Za-z]{2,}\b", relationships))

    pages = data.get("pages", [])
    if isinstance(pages, list):
        for page in pages:
            if not isinstance(page, dict):
                continue
            key_characters = page.get("key_characters", [])
            if isinstance(key_characters, list):
                candidates.extend(str(character) for character in key_characters)
            elif key_characters:
                candidates.append(str(key_characters))

    conflicts: list[str] = []
    seen: set[str] = set()
    for candidate in candidates:
        for token in re.findall(r"[A-Za-z]+", candidate.lower()):
            if token in _TAMIL_FAMOUS_LITERARY_NAMES and token not in seen:
                seen.add(token)
                conflicts.append(candidate)
                break
    return conflicts


def _palm_leaf_scroll_conflicts(candidate_text: str) -> list[str]:
    """Flag scroll terminology when the outline is clearly about palm-leaf records."""
    lower = candidate_text.lower()
    if "scroll" not in lower:
        return []
    palm_leaf_markers = (
        "palm leaf",
        "palm-leaf",
        "palmyra",
        "panai-olai",
        "olai",
        "ezhuthani",
        "stylus",
        "scribe",
        "manuscript",
    )
    if not any(marker in lower for marker in palm_leaf_markers):
        return []
    return ["scroll terminology in palm-leaf manuscript context"]


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------


async def _chat_with_qwen_fallback(
    ollama: OllamaClient,
    *,
    primary_model: str,
    fallback_model: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
    think: bool,
    response_format: str | None = None,
) -> dict[str, Any]:
    """Try primary model; fall back to fallback model on exception."""
    for model in (primary_model, fallback_model):
        try:
            kwargs: dict[str, Any] = {}
            if response_format is not None:
                kwargs["format"] = response_format
            return await ollama.chat(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                think=think,
                **kwargs,
            )
        except Exception:
            logger.warning("_chat_with_qwen_fallback.fail", model=model, exc_info=True)
            if model == fallback_model:
                raise
    return {"message": {"content": "{}"}}


def _parse_json(content: str) -> dict[str, Any]:
    """Strip thinking blocks and markdown fences, then parse JSON.

    Returns a dict on success.  On failure returns a fallback dict with the
    original content stored under ``content`` and ``_parse_fallback=True``.
    """
    text = re.sub(r"<thinking>.*?</thinking>\s*", "", content, flags=re.DOTALL)
    text = re.sub(r"```(?:json)?\s*|\s*```", "", text)
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Hot-temperature callers quote prose; unescaped newlines inside strings
    # are the most common defect. strict=False tolerates control characters.
    try:
        return json.loads(text, strict=False)
    except json.JSONDecodeError:
        pass
    # Models sometimes wrap the JSON in commentary despite instructions:
    # parse the outermost {...} block as a last resort.
    start = text.find("{")
    end = text.rfind("}")
    if 0 <= start < end:
        try:
            return json.loads(text[start : end + 1], strict=False)
        except json.JSONDecodeError:
            pass
        salvaged = _salvage_json_with_trailing_garbage(text[start:])
        if salvaged is not None:
            return salvaged
    return {"content": content, "_parse_fallback": True}


def _salvage_json_with_trailing_garbage(text: str) -> dict[str, Any] | None:
    """Recover JSON that degenerates near the end (stray fragments after the
    last complete value, or a hard truncation): trim trailing lines and
    re-close whatever brackets remain open.
    """
    lines = text.splitlines()
    for cut in range(len(lines) - 1, max(len(lines) - 12, 0), -1):
        candidate = "\n".join(lines[:cut]).rstrip().rstrip(",")
        open_braces = candidate.count("{") - candidate.count("}")
        open_brackets = candidate.count("[") - candidate.count("]")
        if open_braces < 0 or open_brackets < 0:
            continue
        closed = candidate + "]" * open_brackets + "}" * open_braces
        try:
            parsed = json.loads(closed, strict=False)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict) and parsed:
            return parsed
    return None


def _feedback_to_text(value: Any) -> str:
    """Render a QA-issue object into a human-readable string."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        page = value.get("page", "")
        issue = value.get("issue", "") or value.get("note", "")
        correction = value.get("correction", "") or value.get("suggestion", "")
        parts = [f"Page {page}:" if page else "", issue, correction]
        return " ".join(p for p in parts if p).strip()
    if isinstance(value, list):
        return "; ".join(_feedback_to_text(item) for item in value)
    return str(value)


def _page_quality_issues(
    *,
    content: str,
    word_count: int,
    page_number: int,
    min_words: int = 350,
    max_words: int = 1500,
    previous_pages: list[Page] | None = None,
    story_bible: dict[str, Any] | None = None,
) -> list[str]:
    """Return a list of quality-issue strings for a single page."""
    issues: list[str] = []
    lower = content.lower()

    # Word count bounds
    if word_count < min_words:
        issues.append(f"Page {page_number}: too short ({word_count} words, min {min_words})")
    hard_max = _hard_page_max_words(max_words)
    if word_count > hard_max:
        issues.append(f"Page {page_number}: too long ({word_count:,} words, max {hard_max:,})")

    # Banned AI phrases (>= 3 hits)
    banned_hits = sum(1 for phrase in _BANNED_AI_PHRASES if phrase.lower() in lower)
    if banned_hits >= 3:
        issues.append(
            f"Page {page_number}: {banned_hits} banned AI phrases found — rewrite to remove them"
        )

    # Low plausibility terms (>= 2 hits)
    low_hits = sum(1 for term in _LOW_PLAUSIBILITY_TERMS if term.lower() in lower)
    if low_hits >= 2:
        issues.append(
            f"Page {page_number}: {low_hits} low-plausibility/fantasy terms — "
            "replace with historically grounded descriptions"
        )

    youth_authority_hits = _youth_authority_hits(content)
    if youth_authority_hits:
        issues.append(
            f"Page {page_number}: implausible youth authority jump "
            f"({', '.join(youth_authority_hits[:3])}) — make the reward supervised, provisional, family-wide, or apprenticed"
        )

    contamination_hits = _domain_contamination_hits(content, story_bible)
    if contamination_hits:
        issues.append(
            f"Page {page_number}: likely cross-story trade contamination "
            f"({', '.join(contamination_hits[:3])}) — align professions and objects with this story bible"
        )

    issues.extend(find_explanation_density_issues(content, page_number=page_number))
    issues.extend(find_teen_clarity_issues(content))

    # Weak openings
    first_80 = lower[:80]
    for phrase in _WEAK_OPENING_PHRASES:
        if phrase in first_80:
            issues.append(
                f"Page {page_number}: weak opening phrase '{phrase}' — "
                "open with a sensory detail instead"
            )
            break

    # Sensory markers on page 1 (< 3 sensory markers)
    if page_number == 1:
        sensory = len(re.findall(
            r"\b(smell|scent|aroma|stank|reek|fragrance|perfume|"
            r"sound|heard|echo|rustle|whisper|noise|silence|quiet|"
            r"felt|touch|cool|warm|hot|cold|rough|smooth|soft|hard|"
            r"saw|sight|light|dark|shadow|glow|gleam|colour|colourful|"
            r"taste|flavour|bitter|sweet|salt|salty|sour)\b",
            lower,
        ))
        if sensory < 3:
            issues.append(
                f"Page 1: only {sensory} sensory markers — "
                "open with a rich sensory panorama (smell, sound, sight, feel)"
            )

    # Dialogue presence (page > 1 without quotes)
    if page_number > 1 and "\"" not in content and "'" not in content:
        issues.append(
            f"Page {page_number}: no dialogue detected — "
            "consider adding a moment of character speech"
        )

    # Paragraph breaks (< 4)
    paragraphs = [p for p in content.split("\n") if p.strip()]
    if len(paragraphs) < 4:
        issues.append(
            f"Page {page_number}: only {len(paragraphs)} paragraph(s) — "
            "break into 4+ paragraphs for readability"
        )

    # Repeated openings vs previous pages
    if previous_pages:
        prev = previous_pages
        opening_words = " ".join(content.split()[:6]).lower()
        for pp in prev:
            pp_opening = " ".join(pp.content.split()[:6]).lower()
            if opening_words and pp_opening and opening_words == pp_opening:
                issues.append(
                    f"Page {page_number}: opening repeats previous page {pp.number} — vary rhythm"
                )
                break

    # Stacked fake hooks
    stacked_hits = sum(1 for term in _STACKED_FAKE_HOOK_TERMS if term.lower() in lower)
    if stacked_hits >= 1:
        issues.append(
            f"Page {page_number}: contains stacked/improbable hook — "
            "pay off previous tension before adding new mystery"
        )

    # Repetition sweep: continuity-rule objects should not appear more than once per page
    # (these are common AI nervous tics). Derive phrases from story bible if available.
    _repetition_phrases: list[str] = []
    if story_bible:
        rules = story_bible.get("continuity_rules", [])
        if isinstance(rules, list):
            for rule in rules:
                if isinstance(rule, str):
                    # Extract likely object phrases (2-4 words) from continuity rules
                    words = rule.lower().split()
                    for n in range(2, min(5, len(words) + 1)):
                        phrase = " ".join(words[:n])
                        if len(phrase) > 6 and phrase not in _repetition_phrases:
                            _repetition_phrases.append(phrase)
        # Also check named entities that are objects/tools
        entities = story_bible.get("named_entities", {})
        if isinstance(entities, dict):
            for key, val in entities.items():
                if isinstance(val, str) and key in ("main_object", "tool", "weapon", "artifact"):
                    _repetition_phrases.append(val.lower())
    # Fallback generic tics if bible has no continuity rules
    if not _repetition_phrases:
        _repetition_phrases = [
            "the weight of the", "the truth would be",
            "the record that", "the honor was",
        ]
    for phrase in _repetition_phrases:
        count = lower.count(phrase)
        if count >= 2:
            issues.append(
                f"Page {page_number}: repeats '{phrase}' {count} times — "
                "remove repetitive nervous tics; mention objects only when they matter"
            )
            break

    # Sentence-opening diversity: flag if >40% of paragraphs start with protagonist's name
    if previous_pages:
        protagonist_name = ""
        for pp in previous_pages:
            if pp.number == 1:
                # crude extraction: first capitalized word in first sentence
                first_sent = pp.content.split(".")[0] if "." in pp.content else pp.content
                words = first_sent.split()
                for w in words:
                    if w[0].isupper() and len(w) > 2:
                        protagonist_name = w.strip(",.\"'").lower()
                        break
                break
        if protagonist_name:
            para_starts = [p.split()[0].lower().strip(",.\"'") if p.split() else "" for p in paragraphs]
            name_starts = sum(1 for s in para_starts if s == protagonist_name)
            if len(para_starts) > 0 and name_starts / len(para_starts) > 0.4:
                issues.append(
                    f"Page {page_number}: {name_starts}/{len(para_starts)} paragraphs start with "
                    f"the protagonist's name — vary sentence openings (use setting, action, object, dialogue)"
                )

    # Talky middle check (pages 3–5): flag if >70% dialogue by word count
    if page_number in (3, 4, 5):
        dialogue_words = 0
        total_words = len(content.split())
        # crude: count words inside quotes
        for match in re.finditer(r'"([^"]*)"', content):
            dialogue_words += len(match.group(1).split())
        for match in re.finditer(r"'([^']*)'", content):
            dialogue_words += len(match.group(1).split())
        if total_words > 0 and dialogue_words / total_words > 0.70:
            issues.append(
                f"Page {page_number}: {int(dialogue_words/total_words*100)}% dialogue — "
                "add physical action, environmental pressure, or craft labor to break up talk"
            )

    # Abstract thematic closing sentence check (last paragraph)
    if paragraphs:
        last_para = paragraphs[-1].lower()
        abstract_closers = (
            "he realized that", "she realized that", "he understood that", "she understood that",
            "the truth would be", "the honor was not", "the title was merely",
            "not just copying", "not just an apprentice", "not just a",
            "he was not just", "she was not just",
        )
        for phrase in abstract_closers:
            if phrase in last_para:
                issues.append(
                    f"Page {page_number}: last paragraph ends with abstract thematic summary — "
                    "close with action, dialogue, or a concrete image instead"
                )
                break

    # Categorize issues for monitoring
    category_counts: dict[str, int] = {
        "banned_phrases": 0,
        "low_plausibility": 0,
        "anachronism": 0,
        "weak_opening": 0,
        "sensory": 0,
        "dialogue": 0,
        "paragraphs": 0,
        "repetition": 0,
        "opening_diversity": 0,
        "talky_middle": 0,
        "abstract_closer": 0,
        "stacked_hook": 0,
        "repeated_opening": 0,
        "period_voice": 0,
        "unsafe_proof": 0,
        "youth_authority": 0,
        "domain_contamination": 0,
        "explanation_density": 0,
        "teen_clarity": 0,
    }
    for issue in issues:
        issue_lower = issue.lower()
        if "banned" in issue_lower:
            category_counts["banned_phrases"] += 1
        elif "low plausibility" in issue_lower:
            category_counts["low_plausibility"] += 1
        elif "anachronism" in issue_lower:
            category_counts["anachronism"] += 1
        elif "weak opening" in issue_lower:
            category_counts["weak_opening"] += 1
        elif "sensory" in issue_lower:
            category_counts["sensory"] += 1
        elif "dialogue" in issue_lower:
            category_counts["dialogue"] += 1
        elif "paragraph" in issue_lower:
            category_counts["paragraphs"] += 1
        elif "repetition" in issue_lower:
            category_counts["repetition"] += 1
        elif "opening diversity" in issue_lower:
            category_counts["opening_diversity"] += 1
        elif "talky middle" in issue_lower:
            category_counts["talky_middle"] += 1
        elif "abstract thematic" in issue_lower:
            category_counts["abstract_closer"] += 1
        elif "stacked" in issue_lower:
            category_counts["stacked_hook"] += 1
        elif "opening repeats" in issue_lower:
            category_counts["repeated_opening"] += 1
        elif "modern science" in issue_lower or "period-observable" in issue_lower:
            category_counts["period_voice"] += 1
        elif "unsafe" in issue_lower or "proof scene" in issue_lower:
            category_counts["unsafe_proof"] += 1
        elif "youth authority" in issue_lower:
            category_counts["youth_authority"] += 1
        elif "cross-story" in issue_lower or "trade contamination" in issue_lower:
            category_counts["domain_contamination"] += 1
        elif "explanation density" in issue_lower:
            category_counts["explanation_density"] += 1
        elif "teen clarity" in issue_lower:
            category_counts["teen_clarity"] += 1

    if issues:
        logger.info(
            "page_quality_issues.found",
            page=page_number,
            issues=len(issues),
            **category_counts,
        )

    return issues


def _hard_page_max_words(max_words: int) -> int:
    """Return the absolute ceiling for a page, allowing some overflow."""
    return max(max_words + 250, int(max_words * 1.2))


def _clean_page_content(content: str, empire: Any | None = None) -> str:
    """Apply regex replacements for banned or anachronistic words.

    If *empire* is provided, era-specific anachronism replacements are applied
    in addition to the global banned-word list.
    """
    # Global AI-cliche replacements (apply to every empire)
    replacements = list(_PERIOD_VOICE_REPLACEMENTS) + [
        (r"\bin the heart of\b", "inside"),
        (r"\bdelve into\b", "look closely at"),
        (r"\bdiving into\b", "examining"),
        (r"\brich tapestry\b", "many-sided world"),
        (r"\bwoven tapestry\b", "many-sided world"),
        (r"\btapestry\b", "pattern"),
        (r"\bbustling\b", "busy"),
        (r"\bvibrant\b", "bright"),
        (r"\btestament to\b", "proof of"),
        (r"\bdemon\b", "danger"),
        (r"\bmonster\b", "danger"),
        (r"\bdragon\b", "furnace"),
        (r"\bleviathan\b", "large ship"),
        (r"\bgiant shadow\b", "dark shape"),
        (r"\bdeck plates\b", "deck planks"),
        (r"\bmystical realm\b", "distant place"),
        (r"\benchanted\b", "beautiful"),
        (r"\bbeacons of\b", "signals of"),
        (r"\bbeacon of hope\b", "sign of hope"),
        (r"\bresilience\b", "strength"),
        (r"\bresilient spirit\b", "strong spirit"),
        (r"\bluminous\b", "bright"),
        (r"\bluminescent\b", "glowing"),
        (r"\bpoignant\b", "moving"),
        (r"\bpoignantly\b", "movingly"),
        (r"\bwhimsical\b", "playful"),
        (r"\bmetropolis\b", "city"),
        (r"\bundoubtedly\b", "clearly"),
        (r"\bundeniably\b", "truly"),
    ]

    # Empire-specific anachronism replacements
    if empire is not None:
        replacements.extend(_get_empire_anachronism_replacements(empire))

    result = content
    for pattern, replacement in replacements:
        result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
    return result


def _clean_metadata_text(text: str, empire: Any | None = None) -> str:
    """Clean story title/subtitle/summary without changing their meaning."""
    cleaned = _clean_page_content(str(text or ""), empire=empire)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _clean_outline_text_values(value: Any, empire: Any | None = None) -> Any:
    """Recursively clean generated outline string values."""
    if isinstance(value, str):
        return _clean_metadata_text(value, empire=empire)
    if isinstance(value, list):
        return [_clean_outline_text_values(item, empire=empire) for item in value]
    if isinstance(value, dict):
        return {
            key: _clean_outline_text_values(item, empire=empire)
            for key, item in value.items()
        }
    return value


def _looks_complete_page(content: str) -> bool:
    """Heuristic: is the page text a complete thought (not truncated mid-sentence)?"""
    if not content:
        return False
    stripped = content.strip()
    if not stripped:
        return False
    # Last char should be sentence-ending punctuation
    if stripped[-1] not in {".", "!", "?", '"', "'", "\u201d", "\u2019"}:
        return False
    # Quote count balanced
    if stripped.count('"') % 2 != 0:
        return False
    # Last word not a dangling connector
    dangling = {
        "and", "but", "because", "while", "toward", "into",
        "with", "without", "where", "when", "then",
    }
    last_word = stripped.rstrip(".!?\"").split()[-1].lower() if stripped.rstrip(".!?\"").split() else ""
    return last_word not in dangling


def _trim_to_last_complete_sentence(content: str) -> str:
    """Find the last sentence-ending punctuation and trim trailing fragment.

    If the trailing fragment is short (< 24 words), discard it.
    """
    if not content:
        return content
    stripped = content.strip()
    # Find all sentence-ending positions
    matches = list(re.finditer(r"[.!?](?:\s|\"|'|\u201d|\u2019|$)", stripped))
    if not matches:
        return stripped
    last_match = matches[-1]
    end_pos = last_match.end()
    trailing = stripped[end_pos:].strip()
    trailing_words = len(trailing.split()) if trailing else 0
    if trailing_words > 0 and trailing_words < 24:
        return stripped[:end_pos].rstrip() + last_match.group(0)[0]
    return stripped


def _combine_truncated_page(content_so_far: str, continuation: str) -> str:
    """Join after trimming content_so_far to its last complete sentence."""
    trimmed = _trim_to_last_complete_sentence(content_so_far)
    if trimmed.endswith(".") or trimmed.endswith("!") or trimmed.endswith("?"):
        return trimmed + " " + continuation.lstrip()
    return trimmed + " " + continuation.lstrip()


async def _extend_short_page(
    *,
    llm: StoryLLMClient,
    title: str,
    page_number: int,
    content_so_far: str,
    page_target_min_words: int,
) -> tuple[str, str | None]:
    """Extend a complete-but-underlength page past the validator's hard floor.

    Returns (combined_content, error_msg_or_None).
    """
    current_words = len(content_so_far.split())
    needed = max(page_target_min_words - current_words + 40, 120)
    previous_ending = " ".join(content_so_far.split()[-40:])
    extension_prompt = (
        f"You wrote page {page_number} of \"{title}\", but at {current_words} "
        f"words it is too short. Continue the scene from its final beat:\n\n"
        f"...{previous_ending}\n\n"
        f"Write roughly {needed} more words that deepen this same scene — "
        f"lived-in detail, a further exchange, the emotional beat given room "
        f"to land — without starting a new plot event or re-explaining "
        f"earlier pages. Close on the same note the page already ends on. "
        f"Do not repeat sentences already written. "
        f"Do not wrap in JSON or markdown."
    )
    try:
        response = await llm.write_page(
            system_prompt=STORY_PAGE_SYSTEM,
            user_prompt=extension_prompt,
            max_tokens=max(int(needed * 4), 1200),
            think=getattr(llm, "settings", get_settings()).page_writer_think,
        )
        extension_text = _extract_page_text(str(response.get("content", "")))
        if not extension_text:
            return content_so_far, "extension returned empty text"
        return _combine_truncated_page(content_so_far, extension_text), None
    except Exception as e:
        return content_so_far, str(e)


async def _continue_truncated_page(
    *,
    llm: StoryLLMClient,
    title: str,
    page_number: int,
    content_so_far: str,
    page_target_max_words: int,
    page_max_words: int,
) -> tuple[str, str | None]:
    """If a page hit the token limit, ask the model to continue from where it left off.

    Returns (combined_content, error_msg_or_None).
    """
    remaining_words = max(page_max_words - len(content_so_far.split()), 100)
    previous_ending = " ".join(content_so_far.split()[-40:])
    continuation_prompt = (
        f"You were writing page {page_number} for \"{title}\". "
        f"You ran out of space mid-scene. Continue naturally from:\n\n"
        f"...{previous_ending}\n\n"
        f"Write the next {remaining_words} words to finish the scene. "
        f"Do not repeat what was already written. "
        f"Do not wrap in JSON or markdown."
    )
    try:
        response = await llm.write_page(
            system_prompt=STORY_PAGE_SYSTEM,
            user_prompt=continuation_prompt,
            max_tokens=int(remaining_words * 2.5),
            think=getattr(llm, "settings", get_settings()).page_writer_think,
        )
        continuation_text = _extract_page_text(str(response.get("content", "")))
        if not continuation_text:
            return content_so_far, "continuation returned empty text"
        combined = _combine_truncated_page(content_so_far, continuation_text)
        return combined, None
    except Exception as e:
        return content_so_far, f"continuation failed: {e}"


def _extract_page_text(raw_content: str) -> str:
    """Try to parse JSON to extract the 'content' key; fall back to raw text."""
    parsed = _parse_json(raw_content)
    content = parsed.get("content", "")
    if content and isinstance(content, str):
        return content.strip()
    if raw_content.strip():
        return raw_content.strip()
    return str(content).strip() if content else ""


def _write_partial_checkpoint(state: StoryState, pages: list[Page]) -> None:
    """Save partial generation results so progress is not lost on crash.

    Skipped during tests (detected via PYTEST_CURRENT_TEST env var).
    """
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    settings = get_settings()
    checkpoint_dir = settings.generation_checkpoint_path
    if not checkpoint_dir:
        return
    try:
        out = {
            "story_id": state.get("story_id", ""),
            "title": state.get("title", ""),
            "subtitle": state.get("subtitle", ""),
            "summary": state.get("summary", ""),
            "pages": [
                {"number": p.number, "content": p.content, "word_count": p.word_count}
                for p in pages
            ],
            "saved_at": datetime.now(UTC).isoformat(),
        }
        path = Path(checkpoint_dir) / "last_generation.partial.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    except Exception:
        logger.warning("partial_checkpoint.write_failed", exc_info=True)


def _story_so_far(pages: list[Page]) -> str:
    """Return the full prose of every page written so far.

    The page writer must see the actual book, not a skeleton: re-established
    settings, restated stakes, and recycled idioms all come from writing pages
    near-blind. A 12-page story tops out around 100k chars — far inside the
    model's context window; the cap is a defensive bound only.
    """
    if not pages:
        return "(this is page 1 — nothing has been written yet)"
    parts = [f"--- Page {p.number} ---\n{p.content}" for p in pages if p.content]
    return _compact_text("\n\n".join(parts), 300_000)


def _format_page_continuity_state(continuity_state: dict[str, Any]) -> str:
    """Render compact page-continuity state for prompts."""
    if not continuity_state:
        return "(no pages written yet)"
    keep = {
        "protagonist_progress": continuity_state.get("protagonist_progress", []),
        "relationship_progress": continuity_state.get("relationship_progress", []),
        "open_threads": continuity_state.get("open_threads", []),
        "resolved_threads": continuity_state.get("resolved_threads", []),
        "important_objects": continuity_state.get("important_objects", []),
        "last_page_turn": continuity_state.get("last_page_turn", ""),
    }
    return _compact_text(json.dumps(keep, ensure_ascii=False, indent=2), 2500)


def _update_page_continuity_state(
    continuity_state: dict[str, Any],
    *,
    page_number: int,
    outline_page: dict[str, Any],
    page_content: str,
) -> dict[str, Any]:
    """Deterministically update compact story continuity after each page."""
    state = dict(continuity_state or {})
    protagonist_progress = list(state.get("protagonist_progress", []))
    relationship_progress = list(state.get("relationship_progress", []))
    open_threads = list(state.get("open_threads", []))
    resolved_threads = list(state.get("resolved_threads", []))
    important_objects = list(state.get("important_objects", []))

    character_turn = str(outline_page.get("character_turn", "") or "").strip()
    plot_turn = str(outline_page.get("plot_turn", "") or "").strip()
    thread_resolution = str(outline_page.get("thread_resolution", "") or "").strip()
    what_could_go_wrong = str(outline_page.get("what_could_go_wrong", "") or "").strip()
    key_chars = outline_page.get("key_characters", [])
    characters = ", ".join(str(c) for c in key_chars) if isinstance(key_chars, list) else str(key_chars)

    if character_turn:
        protagonist_progress.append(f"Page {page_number}: {character_turn}")
    if characters:
        relationship_progress.append(f"Page {page_number}: on page together: {characters}")
    if what_could_go_wrong and page_number == 1 or what_could_go_wrong and "resolved" not in what_could_go_wrong.lower():
        open_threads.append(f"Page {page_number}: {what_could_go_wrong}")
    if thread_resolution:
        resolved_threads.append(f"Page {page_number}: {thread_resolution}")

    object_candidates = re.findall(
        r"\b(?:plate|ring|stylus|seal|sword|letter|map|rod|string|boat|bell|idol|coin|ledger|charter|key|drum|cloth|basket|horse|elephant)\b",
        page_content.lower(),
    )
    for obj in object_candidates[:8]:
        if obj not in important_objects:
            important_objects.append(obj)

    def _tail(items: list[Any], n: int = 8) -> list[Any]:
        return items[-n:]

    return {
        "protagonist_progress": _tail(protagonist_progress),
        "relationship_progress": _tail(relationship_progress),
        "open_threads": _tail(open_threads),
        "resolved_threads": _tail(resolved_threads),
        "important_objects": _tail(important_objects, 12),
        "last_page_turn": plot_turn,
    }


def _compact_text(value: str, max_chars: int) -> str:
    """Truncate text to max_chars, breaking at a word boundary."""
    if not value:
        return ""
    if len(value) <= max_chars:
        return value
    truncated = value[:max_chars]
    last_space = truncated.rfind(" ")
    if last_space > max_chars // 2:
        return truncated[:last_space] + "..."
    return truncated + "..."


def _outline_text(value: Any) -> str:
    """Normalize optional outline fields to plain text for validators/prompts."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float, bool)):
        return str(value)
    if isinstance(value, list):
        return " ".join(_outline_text(item) for item in value if item is not None)
    if isinstance(value, dict):
        return " ".join(
            f"{_outline_text(key)} {_outline_text(item)}"
            for key, item in value.items()
            if item is not None
        )
    return str(value)


def _is_qwen_model(model: str) -> bool:
    """Return whether a configured Ollama model is in the Qwen family."""
    return "qwen" in (model or "").lower()


def _structured_json_think_allowed(model: str, max_tokens: int, think: bool) -> bool:
    """Choose thinking mode for structured JSON calls.

    Qwen thinking is useful for large planning calls, but short JSON reviewer
    calls often spend the entire ``num_predict`` budget on reasoning and then
    return truncated/empty final JSON. Keep thinking for generous budgets; use
    direct non-thinking JSON for compact graders.
    """
    if not think:
        return False
    if _is_qwen_model(model) and max_tokens < 12000:
        return False
    return True


def _compact_story_bible(story_bible: dict[str, Any]) -> str:
    """Return a compact JSON of the most important story bible fields."""
    compact: dict[str, Any] = {}
    if "protagonist" in story_bible:
        compact["protagonist"] = story_bible["protagonist"]
    relationships = story_bible.get("important_relationships", [])
    if isinstance(relationships, list):
        compact["relationships"] = relationships[:3]
    entities = story_bible.get("named_entities", {})
    if isinstance(entities, dict):
        compact["named_entities"] = entities
    elif isinstance(entities, list):
        compact["named_entities"] = entities[:5]
    rules = story_bible.get("continuity_rules", [])
    if isinstance(rules, list):
        compact["continuity_rules"] = rules[:5]
    anchors = story_bible.get("historical_anchors", [])
    if isinstance(anchors, list):
        compact["historical_anchors"] = anchors[:5]
    return json.dumps(compact, ensure_ascii=False, indent=2)


def _select_image_pages(pages: list[Page]) -> list[Page]:
    """Return first, middle, and last pages for image generation."""
    if len(pages) <= 3:
        return list(pages)
    mid = (len(pages) - 1) // 2
    return [pages[0], pages[mid], pages[-1]]


def _story_brief_keywords(text: str) -> set[str]:
    """Extract 4+ letter words, filtering stop words."""
    words = re.findall(r"\b[a-z]{4,}\b", text.lower())
    return {w for w in words if w not in _STOP_WORDS}


def _outline_uniqueness_issues(
    data: dict[str, Any],
    existing_story_briefs: list[str],
) -> list[str]:
    """Check if the outline is too similar to an existing story via Jaccard similarity."""
    issues: list[str] = []
    if not existing_story_briefs:
        return issues

    candidate_text = " ".join([
        str(data.get("title", "")),
        str(data.get("subtitle", "")),
        str(data.get("summary", "")),
        json.dumps(data.get("story_bible", {}), ensure_ascii=False),
        json.dumps(data.get("pages", []), ensure_ascii=False),
    ])
    new_keywords = _story_brief_keywords(candidate_text)
    if not new_keywords:
        return issues
    for i, brief in enumerate(existing_story_briefs):
        existing_kw = _story_brief_keywords(brief)
        if not existing_kw:
            continue
        intersection = new_keywords & existing_kw
        if len(intersection) >= 8:
            similarity = len(intersection) / max(1, min(len(new_keywords), len(existing_kw)))
            if similarity >= 0.25:
                issues.append(
                    f"outline is too similar (Jaccard {similarity:.0%}) to existing story #{i + 1} "
                    f"({len(intersection)} shared keywords) — choose a different premise"
                )
    return issues


def _outline_quality_issues(
    data: dict[str, Any],
    *,
    empire: Any | None = None,
    page_count_min: int | None = None,
    page_count_max: int | None = None,
    existing_story_briefs: list[str] | None = None,
    existing_story_memories: list[dict[str, Any]] | None = None,
) -> list[str]:
    """Validate the generated outline for quality and completeness."""
    issues: list[str] = []

    pages = data.get("pages", [])
    if not isinstance(pages, list) or not pages:
        issues.append("Outline: 'pages' is missing or empty")
        return issues

    # Page count range
    if page_count_min is not None and len(pages) < page_count_min:
        issues.append(f"Only {len(pages)} pages, minimum is {page_count_min}")
    if page_count_max is not None and len(pages) > page_count_max:
        issues.append(f"{len(pages)} pages exceeds maximum of {page_count_max}")

    # Story bible
    bible = data.get("story_bible", {})
    if not isinstance(bible, dict):
        issues.append("Outline: story_bible must be a dict")
        return issues

    protagonist = bible.get("protagonist", {})
    if isinstance(protagonist, dict):
        name = _outline_text(protagonist.get("name")).strip()
        if not name:
            issues.append("story_bible: protagonist name is missing or blank")
        role = _outline_text(protagonist.get("role")).strip()
        if not role:
            issues.append("story_bible: protagonist role is missing or blank")
    else:
        issues.append("story_bible: protagonist must be a dict with 'name'")

    if "important_relationships" not in bible:
        issues.append("story_bible: missing important_relationships")
    if "continuity_rules" not in bible:
        issues.append("story_bible: missing continuity_rules")

    # Name rationale — must exist, but etymology markers are fine
    # (prompt already instructs against false etymologies)
    if "name_rationale" not in bible:
        issues.append("story_bible: missing name_rationale")

    if "named_entities" not in bible:
        issues.append("story_bible: missing named_entities")

    story_engine = bible.get("story_engine")
    if not isinstance(story_engine, dict):
        issues.append("story_bible: missing story_engine")
    else:
        for required_key in (
            "social_world",
            "conflict_engine",
            "resolution_mode",
            "authority_mode",
            "similarity_risk",
        ):
            if not _outline_text(story_engine.get(required_key)).strip():
                issues.append(f"story_bible.story_engine: missing {required_key}")
        issues.extend(
            find_repeated_story_engine(
                story_engine,
                existing_story_memories or [],
            )
        )

    candidate_text = " ".join([
        str(data.get("title", "")),
        str(data.get("subtitle", "")),
        str(data.get("summary", "")),
        json.dumps(bible, ensure_ascii=False),
        json.dumps(pages, ensure_ascii=False),
    ])

    palm_leaf_conflicts = _palm_leaf_scroll_conflicts(candidate_text)
    if palm_leaf_conflicts:
        issues.append(
            "outline uses scroll/unroll terminology for palm-leaf manuscript material "
            "— use palm-leaf leaves, folios, tied bundles, olai records, or manuscript "
            "books instead"
        )

    metadata_text = " ".join([
        str(data.get("title", "")),
        str(data.get("subtitle", "")),
        str(data.get("summary", "")),
    ]).lower()
    metadata_banned = [
        phrase for phrase in _BANNED_AI_PHRASES if phrase.lower() in metadata_text
    ]
    if metadata_banned:
        issues.append(
            "metadata contains banned AI phrase(s): "
            + ", ".join(metadata_banned[:5])
            + " — rewrite title/subtitle/summary in concrete period language"
        )

    youth_authority_hits = _youth_authority_hits(candidate_text)
    if youth_authority_hits:
        issues.append(
            "outline grants a child implausible adult authority "
            f"({', '.join(youth_authority_hits[:3])}); make recognition "
            "supervised, provisional, family-wide, or apprenticed instead"
        )

    dynastic_conflicts = _dynastic_name_conflicts(data, empire)
    if dynastic_conflicts:
        issues.append(
            "major invented character name reads like another dynasty label: "
            + ", ".join(dynastic_conflicts[:4])
            + " — choose a culturally plausible personal name instead"
        )

    literary_conflicts = _famous_literary_name_conflicts(data, empire)
    if literary_conflicts:
        issues.append(
            "major invented character name collides with famous regional literary figure(s): "
            + ", ".join(literary_conflicts[:4])
            + " — choose less loaded period-plausible personal names instead"
        )

    contamination_hits = _domain_contamination_hits(candidate_text, bible)
    if contamination_hits:
        issues.append(
            "outline likely carries cross-story trade contamination: "
            + ", ".join(contamination_hits[:4])
            + " — align all professions, tools, and metaphors with this premise"
        )

    # Uniqueness strategy
    if existing_story_briefs and "uniqueness_strategy" not in bible:
        issues.append("story_bible: missing uniqueness_strategy (existing stories exist)")

    # Female character agency
    if "female_character_agency" not in bible:
        issues.append("story_bible: missing female_character_agency")

    # Female character presence on >= 25% of pages
    pages_with_female = 0
    for page in pages:
        if not isinstance(page, dict):
            continue
        characters = page.get("key_characters", [])
        if isinstance(characters, list):
            for name_entry in characters:
                name_str = str(name_entry) if not isinstance(name_entry, str) else name_entry
                if _is_female_name(name_str) or _has_female_in_description(name_str):
                    pages_with_female += 1
                    break
        elif isinstance(characters, str) and (
            _has_female_in_description(characters) or _is_female_name(characters)
        ):
            pages_with_female += 1
    threshold = max(1, int(len(pages) * 0.25))
    if pages_with_female < threshold:
        issues.append(
            f"Female characters appear on only {pages_with_female}/{len(pages)} pages "
            f"(need >= {threshold})"
        )

    # what_could_go_wrong on >= 33% of pages (min 2 obstacles)
    obstacle_count = 0
    for page in pages:
        if not isinstance(page, dict):
            continue
        wcgw = _outline_text(page.get("what_could_go_wrong"))
        if wcgw.strip():
            obstacle_count += 1
    min_obstacles = max(2, int(len(pages) * 0.33))
    if obstacle_count < min_obstacles:
        issues.append(
            f"Only {obstacle_count}/{len(pages)} pages have what_could_go_wrong "
            f"(need >= {min_obstacles})"
        )

    # Per-page outline keys
    for page in pages:
        if not isinstance(page, dict):
            continue
        pn = page.get("page_number", "?")
        for key in ("plot_turn", "character_turn"):
            if not _outline_text(page.get(key)).strip():
                issues.append(f"Page {pn}: missing {key}")
        if page.get("page_number", 1) > 1:
            payoff = _outline_text(page.get("payoff_from_previous_hook"))
            if not payoff.strip():
                issues.append(f"Page {pn}: missing payoff_from_previous_hook")
        hist = _outline_text(page.get("historical_fact_woven_in"))
        if not hist.strip():
            issues.append(f"Page {pn}: missing historical_fact_woven_in")

    # Action beat ratio: at least 50% of pages should have physical action
    action_keywords = (
        "walk", "run", "climb", "build", "carve", "forge", "sail", "ride",
        "swim", "row", "climb", "dig", "melt", "cast", "weave", "sew",
        "cook", "hunt", "fish", "fight", "storm", "rain", "flood",
        "burn", "break", "cut", "throw", "carry", "drag", "push",
        "travel", "march", "flee", "chase", "race", "dance", "sing",
        "hammer", "chisel", "polish", "grind", "mix", "pour",
        "soak", "rinse", "wash", "dye", "boil", "stir", "strain",
        "sort", "weigh", "measure", "pack", "sell", "buy", "bargain",
        "plant", "harvest", "pound", "knead", "bake", "sweep", "lift",
        "pull", "tie", "untie", "repair", "mend", "patch", "open",
        "close", "hide", "search", "find", "fetch", "deliver", "test",
    )
    action_pages = 0
    for page in pages:
        if not isinstance(page, dict):
            continue
        text = " ".join([
            _outline_text(page.get("scene_description")),
            _outline_text(page.get("plot_turn")),
            _outline_text(page.get("what_could_go_wrong")),
        ]).lower()
        if any(kw in text for kw in action_keywords):
            action_pages += 1
    min_action_pages = max(1, int(len(pages) * 0.5))
    if action_pages < min_action_pages:
        issues.append(
            f"Only {action_pages}/{len(pages)} pages have physical action beats "
            f"(need >= {min_action_pages})"
        )

    # Antagonist comeback: final page should show resistance
    if pages:
        final_page = pages[-1]
        if isinstance(final_page, dict):
            final_text = " ".join([
                _outline_text(final_page.get("plot_turn")),
                _outline_text(final_page.get("what_could_go_wrong")),
                _outline_text(final_page.get("scene_description")),
            ]).lower()
            resistance_keywords = (
                "refuse", "resist", "fight back", "push back", "retaliate",
                "threaten", "demand", "counter", "argue", "protest",
                "hold out", "stand firm", "defy", "rebuff", "challenge",
            )
            if not any(kw in final_text for kw in resistance_keywords):
                issues.append(
                    "Final page lacks antagonist resistance — add a specific comeback "
                    "(what leverage they try, what they say, how they resist)"
                )

    # Stakes alignment: summary should mention stakes that appear in climax
    summary_text = _outline_text(data.get("summary")).lower()
    climax_pages = pages[-2:] if len(pages) >= 2 else pages
    climax_text = " ".join(
        " ".join([
            _outline_text(p.get("scene_description")),
            _outline_text(p.get("plot_turn")),
        ])
        for p in climax_pages if isinstance(p, dict)
    ).lower()
    # Extract potential stake words from summary (disaster/danger nouns)
    stake_keywords = (
        "flood", "fire", "war", "attack", "invasion", "rebellion",
        "collapse", "famine", "plague", "storm", "surge", "drought",
        "betrayal", "treason", "assassination", "siege", "raid",
        "shipwreck", "earthquake", "curse", "debt", "exile",
    )
    summary_stakes = [kw for kw in stake_keywords if kw in summary_text]
    if summary_stakes:
        missing_in_climax = [kw for kw in summary_stakes if kw not in climax_text]
        if missing_in_climax:
            issues.append(
                f"Summary stakes {missing_in_climax} not reflected in climax pages — "
                f"ensure the climax delivers what the summary promises"
            )

    if existing_story_briefs:
        issues.extend(_outline_uniqueness_issues(data, existing_story_briefs))
        existing_counts = _existing_pattern_counts(existing_story_briefs)
        candidate_hits = _candidate_pattern_hits(data)
        story_count = max(1, len(existing_story_briefs))
        overused_hits = [
            label
            for label in sorted(candidate_hits)
            if existing_counts.get(label, 0) >= max(2, int(story_count * 0.35))
        ]
        if len(overused_hits) >= 3:
            issues.append(
                "outline repeats too many overused batch patterns: "
                + ", ".join(overused_hits[:6])
                + " — change protagonist role, social world, conflict engine, or stakes"
            )
        default_engine = {
            "apprentice protagonist",
            "corrupt/greedy antagonist",
            "sabotage or alteration",
            "royal/imperial commission",
        }
        if len(candidate_hits & default_engine) >= 3:
            issues.append(
                "outline uses the default engine (apprentice/corrupt antagonist/"
                "sabotage/royal commission); replace at least two of those elements"
            )

    # Categorize issues for monitoring
    outline_category_counts: dict[str, int] = {
        "page_count": 0,
        "bible_missing": 0,
        "metadata_ai": 0,
        "period_voice": 0,
        "unsafe_proof": 0,
        "youth_authority": 0,
        "name_conflict": 0,
        "domain_contamination": 0,
        "female_presence": 0,
        "obstacles": 0,
        "outline_keys": 0,
        "uniqueness": 0,
        "action_beats": 0,
        "antagonist_resistance": 0,
        "stakes_alignment": 0,
    }
    for issue in issues:
        issue_lower = issue.lower()
        if "pages," in issue_lower and ("minimum" in issue_lower or "maximum" in issue_lower):
            outline_category_counts["page_count"] += 1
        elif "story_bible:" in issue_lower:
            outline_category_counts["bible_missing"] += 1
        elif "metadata contains banned" in issue_lower:
            outline_category_counts["metadata_ai"] += 1
        elif "modern science" in issue_lower or "period-observable" in issue_lower:
            outline_category_counts["period_voice"] += 1
        elif "unsafe" in issue_lower or "proof device" in issue_lower:
            outline_category_counts["unsafe_proof"] += 1
        elif "youth" in issue_lower and "authority" in issue_lower:
            outline_category_counts["youth_authority"] += 1
        elif "dynasty label" in issue_lower:
            outline_category_counts["name_conflict"] += 1
        elif "cross-story" in issue_lower or "trade contamination" in issue_lower:
            outline_category_counts["domain_contamination"] += 1
        elif "female" in issue_lower:
            outline_category_counts["female_presence"] += 1
        elif "what_could_go_wrong" in issue_lower or "obstacle" in issue_lower:
            outline_category_counts["obstacles"] += 1
        elif "missing" in issue_lower and ("plot_turn" in issue_lower or "character_turn" in issue_lower or "payoff" in issue_lower or "historical_fact" in issue_lower):
            outline_category_counts["outline_keys"] += 1
        elif "uniqueness" in issue_lower or "too similar" in issue_lower:
            outline_category_counts["uniqueness"] += 1
        elif "physical action" in issue_lower:
            outline_category_counts["action_beats"] += 1
        elif "antagonist resistance" in issue_lower or "antagonist" in issue_lower:
            outline_category_counts["antagonist_resistance"] += 1
        elif "stakes" in issue_lower:
            outline_category_counts["stakes_alignment"] += 1

    if issues:
        logger.info(
            "outline_quality_issues.found",
            issues=len(issues),
            **outline_category_counts,
        )

    return issues


def _story_bible_sweep(
    pages: list[Page],
    story_bible: dict[str, Any] | None,
) -> dict[str, Any]:
    """Check that every bible element appears in the full story text.

    Returns a dict with:
        - issues: list of human-readable issue strings
        - metrics: dict of counts for monitoring (missing_names, missing_objects, etc.)
    """
    issues: list[str] = []
    metrics: dict[str, int] = {
        "missing_names": 0,
        "missing_objects": 0,
        "missing_continuity_rules": 0,
        "missing_relationships": 0,
        "missing_want_fear_flaw": 0,
        "total_bible_elements_checked": 0,
    }

    if not pages or not story_bible:
        return {"issues": issues, "metrics": metrics}

    full_text = " ".join(p.content for p in pages if p.content).lower()

    # Check named_entities (characters, objects, places)
    named_entities = story_bible.get("named_entities", {})
    if isinstance(named_entities, dict):
        for role, name in named_entities.items():
            if not name or not isinstance(name, str):
                continue
            if name.strip().lower() in {"none", "null", "n/a", "not applicable"}:
                continue
            metrics["total_bible_elements_checked"] += 1
            if name.lower() not in full_text:
                issues.append(
                    f"Bible sweep: named entity '{name}' ({role}) never appears in story text"
                )
                if role in ("mentor", "captain", "ruler", "officer", "father", "mother", "sibling"):
                    metrics["missing_names"] += 1
                else:
                    metrics["missing_objects"] += 1

    # Check important_relationships
    relationships = story_bible.get("important_relationships", [])
    if isinstance(relationships, list):
        for rel in relationships:
            rel_text = str(rel).lower()
            # Extract names from relationship text (simple heuristic: capitalized words)
            import re
            names_in_rel = re.findall(r"\b[A-Z][a-z]+\b", rel_text)
            for name in names_in_rel:
                metrics["total_bible_elements_checked"] += 1
                if name.lower() not in full_text:
                    issues.append(
                        f"Bible sweep: relationship character '{name}' never appears in story text"
                    )
                    metrics["missing_relationships"] += 1

    # Check continuity_rules
    continuity = story_bible.get("continuity_rules", [])
    if isinstance(continuity, list):
        for rule in continuity:
            rule_text = str(rule).lower()
            # Extract key noun phrases (2-3 word phrases) from rule
            phrases = re.findall(r"\b[a-z]+(?: [a-z]+){1,2}\b", rule_text)
            found = False
            for phrase in phrases:
                if len(phrase) > 5 and phrase in full_text:
                    found = True
                    break
            metrics["total_bible_elements_checked"] += 1
            if not found and phrases:
                issues.append(
                    f"Bible sweep: continuity rule '{rule[:60]}...' not reflected in story text"
                )
                metrics["missing_continuity_rules"] += 1

    # NOTE: want/fear/flaw are deliberately NOT keyword-checked. A literal
    # keyword sweep rewards narration that names the flaw ("her stubborn
    # pride") — the exact tell-don't-show failure the prose rules forbid.
    # Whether the arc is dramatized is judged by literary QA instead.

    logger.info(
        "story_bible_sweep.done",
        issues=len(issues),
        **metrics,
    )
    return {"issues": issues, "metrics": metrics}


def _format_existing_story_briefs(briefs: list[str]) -> str:
    """Format a list of story briefs for inclusion in a prompt."""
    if not briefs:
        return "(no existing stories)"
    formatted = "\n".join(f"- {_clean_metadata_text(b)}" for b in briefs)
    return _compact_text(formatted, 3500)


def _existing_pattern_counts(existing_story_briefs: list[str]) -> Counter[str]:
    """Return coarse repeated story-engine counts from existing briefs.

    These are intentionally broad, not empire-specific. They catch library-level
    sameness such as repeated apprentice stories, corrupt officials, sabotage,
    royal commissions, and maritime plots.
    """
    counts: Counter[str] = Counter()
    patterns = {
        "apprentice protagonist": r"\bapprentice\b",
        "age-formula opening": r"\b(?:ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen)-year-old\b",
        "corrupt/greedy antagonist": r"\b(?:corrupt|greedy|ruthless|dishonest)\b",
        "sabotage or alteration": r"\b(?:sabotag|alter|tamper|confiscat|poison|force|secretly)\b",
        "royal/imperial commission": r"\b(?:royal|imperial|king|queen|emperor|court|treasury|tribute)\b",
        "sea/ship/navigation": r"\b(?:ship|vessel|harbor|port|sea|naval|reef|sail|navigator|pearl|coir|keel|hull)\b",
        "sibling helper": r"\b(?:sister|brother|sibling)\b",
        "ill/dead/absent mentor": r"\b(?:ill|injured|dead|died|vanished|mentor|father|mother)\b",
        "guild/workshop dispute": r"\b(?:guild|workshop|commission|inspector|merchant)\b",
    }
    for brief in existing_story_briefs:
        lower = brief.lower()
        for label, pattern in patterns.items():
            if re.search(pattern, lower):
                counts[label] += 1
    return counts


def _candidate_pattern_hits(data: dict[str, Any]) -> set[str]:
    """Return coarse story-engine labels present in a candidate outline."""
    story_bible = data.get("story_bible", {}) if isinstance(data, dict) else {}
    protagonist = story_bible.get("protagonist", {}) if isinstance(story_bible, dict) else {}
    entities = story_bible.get("named_entities", {}) if isinstance(story_bible, dict) else {}
    candidate_text = " ".join(
        [
            str(data.get("title", "")),
            str(data.get("subtitle", "")),
            str(data.get("summary", "")),
            json.dumps(story_bible, ensure_ascii=False),
            json.dumps(data.get("pages", []), ensure_ascii=False),
        ]
    ).lower()
    role = str(protagonist.get("role", "") if isinstance(protagonist, dict) else "").lower()
    hits: set[str] = set()
    pattern_map = {
        "apprentice protagonist": r"\bapprentice\b",
        "age-formula opening": r"\b(?:ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen)-year-old\b",
        "corrupt/greedy antagonist": r"\b(?:corrupt|greedy|ruthless|dishonest)\b",
        "sabotage or alteration": r"\b(?:sabotag|alter|tamper|confiscat|poison|force|secretly)\b",
        "royal/imperial commission": r"\b(?:royal|imperial|king|queen|emperor|court|treasury|tribute)\b",
        "sea/ship/navigation": r"\b(?:ship|vessel|harbor|port|sea|naval|reef|sail|navigator|pearl|coir|keel|hull)\b",
        "sibling helper": r"\b(?:sister|brother|sibling)\b",
        "ill/dead/absent mentor": r"\b(?:ill|injured|dead|died|vanished|mentor|father|mother)\b",
        "guild/workshop dispute": r"\b(?:guild|workshop|commission|inspector|merchant)\b",
    }
    for label, pattern in pattern_map.items():
        if re.search(pattern, candidate_text) or re.search(pattern, role):
            hits.add(label)
    if isinstance(entities, dict):
        central = " ".join(str(v) for v in entities.values()).lower()
        if re.search(pattern_map["sea/ship/navigation"], central):
            hits.add("sea/ship/navigation")
    return hits


def _build_diversity_guidance(existing_story_briefs: list[str]) -> str:
    """Create compact anti-repetition guidance for the outline prompt."""
    if not existing_story_briefs:
        return (
            "- No existing stories loaded. Still avoid the default template of "
            "formal apprentice + corrupt official + sabotage + royal commission."
        )

    counts = _existing_pattern_counts(existing_story_briefs)
    story_count = max(1, len(existing_story_briefs))
    overused = [
        (label, count)
        for label, count in counts.most_common()
        if count >= max(2, int(story_count * 0.35))
    ]
    lines: list[str] = []
    if overused:
        lines.append("Overused in current library/batch; avoid unless genuinely transformed:")
        for label, count in overused[:7]:
            lines.append(f"- {label}: {count}/{story_count} existing briefs")
    else:
        lines.append("- No single pattern dominates yet; choose a fresh social world and conflict engine.")
    lines.extend(
        [
            "- Prefer everyday stakes before imperial stakes: home, food, river, tools, land, animal, honor, promise, or friendship.",
            "- Prefer mixed conflict engines: accident, misunderstanding, weather, family vow, festival chaos, debt, lost animal, damaged goods, or public embarrassment.",
            "- Make any antagonist socially plausible: duty, fear, debt, pride, law, or family pressure rather than pure evil.",
        ]
    )
    return _compact_text("\n".join(lines), 1600)


def _story_to_brief(story: Any) -> str:
    """Extract title, subtitle, summary, tags from a Story object or dict."""
    if hasattr(story, "title"):
        title = getattr(story, "title", "")
        subtitle = getattr(story, "subtitle", "") or ""
        summary = getattr(story, "summary", "") or ""
        tags = getattr(story, "genre_tags", []) or []
    elif isinstance(story, dict):
        title = story.get("title", "")
        subtitle = story.get("subtitle", "") or ""
        summary = story.get("summary", "") or ""
        tags = story.get("genre_tags", story.get("genreTags", []))
    else:
        return ""
    parts = [title]
    if subtitle:
        parts.append(f"- {subtitle}")
    if summary:
        parts.append(summary)
    if tags:
        parts.append(f"Tags: {', '.join(tags) if isinstance(tags, list) else tags}")
    return _clean_metadata_text(" | ".join(parts))


def _story_memory_to_brief(memory: dict[str, Any]) -> str:
    """Render a structured story-memory row into a compact anti-repetition brief."""
    if not isinstance(memory, dict):
        return ""
    fields = [
        ("title", "Title"),
        ("empire_id", "Empire"),
        ("protagonist_role", "Protagonist"),
        ("main_setting", "Setting"),
        ("central_object", "Object"),
        ("conflict_type", "Conflict"),
        ("antagonist_type", "Antagonist"),
        ("relationship_core", "Relationship"),
        ("emotional_arc", "Arc"),
        ("climax_mechanism", "Climax"),
        ("social_world", "Social world"),
        ("conflict_engine", "Story engine"),
        ("resolution_mode", "Resolution"),
        ("authority_mode", "Authority"),
        ("similarity_risk", "Similarity risk"),
        ("story_shape", "Story shape"),
        ("narration_style", "Narration style"),
        ("opening_device", "Opening device"),
        ("title_syntax", "Title syntax"),
        ("ending_register", "Ending register"),
        ("plot_summary", "Plot"),
    ]
    parts: list[str] = []
    for key, label in fields:
        value = memory.get(key)
        if isinstance(value, str) and value.strip():
            parts.append(f"{label}: {_clean_metadata_text(value.strip())}")
    images = memory.get("distinctive_images")
    if isinstance(images, list) and images:
        parts.append(
            "Spent images: "
            + _clean_metadata_text("; ".join(str(item) for item in images[:5]))
        )
    motifs = memory.get("historical_motifs") or memory.get("keywords")
    if isinstance(motifs, list) and motifs:
        parts.append("Motifs: " + _clean_metadata_text(", ".join(str(item) for item in motifs[:8])))
    return " | ".join(parts)


def _story_shape_for_page_count(page_count: int) -> str:
    """Classify page count into broad library-shape buckets."""
    if page_count <= 0:
        return "unknown"
    if page_count <= 7:
        return "tight single-crisis arc"
    if page_count <= 9:
        return "medium adventure arc"
    return "wide multi-location arc"


def _page_count_distribution(memories: list[dict[str, Any]] | None) -> str:
    """Compact page-count distribution for the outline prompt."""
    counts: Counter[int] = Counter()
    shape_counts: Counter[str] = Counter()
    for memory in memories or []:
        if not isinstance(memory, dict):
            continue
        raw_count = memory.get("page_count")
        try:
            page_count = int(raw_count)
        except (TypeError, ValueError):
            continue
        if 1 <= page_count <= 24:
            counts[page_count] += 1
            story_shape = str(memory.get("story_shape") or _story_shape_for_page_count(page_count)).strip()
            if story_shape:
                shape_counts[story_shape] += 1

    if not counts:
        return "- No saved page-count memory yet; choose the natural count for this story."

    total = sum(counts.values())
    rows = [
        "- Existing page counts: "
        + ", ".join(f"{count}p={qty}" for count, qty in sorted(counts.items()))
        + f" across {total} stories."
    ]
    if shape_counts:
        rows.append(
            "- Existing story shapes: "
            + ", ".join(f"{shape}: {qty}" for shape, qty in shape_counts.most_common())
            + "."
        )
    most_common = counts.most_common(1)[0]
    if most_common[1] >= max(2, total // 3):
        alternative = "6-7 or 10-12" if most_common[0] == 8 else "different"
        rows.append(
            f"- Avoid clustering at {most_common[0]} pages if a {alternative} page shape fits better."
        )
    return "\n".join(rows)


def _top_memory_values(
    memories: list[dict[str, Any]] | None,
    keys: tuple[str, ...],
    *,
    limit: int = 5,
) -> str:
    """Return compact top values from story memory rows."""
    counts: Counter[str] = Counter()
    for memory in memories or []:
        if not isinstance(memory, dict):
            continue
        for key in keys:
            value = memory.get(key)
            if isinstance(value, str) and value.strip():
                counts[_clean_metadata_text(value.strip())] += 1
                break
    if not counts:
        return "(no saved memory yet)"
    return ", ".join(f"{value} ({count})" for value, count in counts.most_common(limit))


def _build_story_tool_report(
    *,
    grounding: dict[str, str],
    existing_story_briefs: list[str],
    existing_story_memories: list[dict[str, Any]] | None,
    diversity_guidance: str,
    page_count_distribution: str,
) -> dict[str, Any]:
    """Build deterministic tool outputs for planning and writing prompts.

    These are not model-generated tools. They are cheap, stable retrieval and
    scanner summaries that give the creative model better context without
    opening another fragile agent loop.
    """
    memories = existing_story_memories or []
    return {
        "empire_fact_lookup": {
            "period_context": _compact_text(grounding.get("period_context", ""), 550),
            "material_culture": _compact_text(grounding.get("material_culture", ""), 700),
            "settings_menu": _compact_text(grounding.get("settings_menu", ""), 700),
            "speech_texture": _compact_text(grounding.get("speech_texture", ""), 450),
        },
        "story_memory_search": {
            "existing_brief_count": len(existing_story_briefs),
            "existing_memory_count": len(memories),
            "page_counts": page_count_distribution,
            "protagonist_roles": _top_memory_values(
                memories,
                ("protagonist_role", "social_world"),
            ),
            "settings": _top_memory_values(
                memories,
                ("main_setting", "social_world"),
            ),
            "central_objects": _top_memory_values(
                memories,
                ("central_object", "main_object"),
            ),
            "conflict_engines": _top_memory_values(
                memories,
                ("conflict_engine", "conflict_type"),
            ),
            "resolution_modes": _top_memory_values(
                memories,
                ("resolution_mode", "climax_mechanism"),
            ),
            "avoid_guidance": _compact_text(diversity_guidance, 900),
        },
        "prose_tools": {
            "scene_momentum_check": (
                "Every page should change one visible thing: what the protagonist "
                "wants, risks, discovers, loses, admits, or repairs."
            ),
            "explanation_density_check": (
                "Use craft/history as proof inside action. Avoid long chains of "
                "because/therefore-style material explanation."
            ),
            "teen_clarity_check": (
                "Prefer clear YA prose: vivid, specific, and readable aloud. If a "
                "line sounds like a textbook, put it in a character's mouth or cut it."
            ),
        },
        "image_anchor_policy": (
            "For illustrated pages, include visible main characters by role/age band, "
            "central object, setting, weather/action, and must-have props. If the "
            "protagonist appears in the page text, the protagonist should normally "
            "be visible unless the page is explicitly object-only."
        ),
    }


def _format_story_tool_report(report: dict[str, Any] | None) -> str:
    """Render deterministic tool outputs compactly for prompts."""
    if not isinstance(report, dict) or not report:
        return "(no tool report available)"

    facts = report.get("empire_fact_lookup", {})
    memory = report.get("story_memory_search", {})
    prose = report.get("prose_tools", {})
    lines = ["TOOL REPORTS (use these as planning constraints):"]
    if isinstance(facts, dict):
        lines.extend(
            [
                "1. empire_fact_lookup:",
                f"- period: {facts.get('period_context', '')}",
                f"- material culture: {facts.get('material_culture', '')}",
                f"- settings menu: {facts.get('settings_menu', '')}",
                f"- speech texture: {facts.get('speech_texture', '')}",
            ]
        )
    if isinstance(memory, dict):
        lines.extend(
            [
                "2. story_memory_search:",
                f"- loaded briefs/memories: {memory.get('existing_brief_count', 0)} briefs, {memory.get('existing_memory_count', 0)} memories",
                f"- page-count memory: {memory.get('page_counts', '')}",
                f"- common roles: {memory.get('protagonist_roles', '')}",
                f"- common settings: {memory.get('settings', '')}",
                f"- common objects: {memory.get('central_objects', '')}",
                f"- common conflicts: {memory.get('conflict_engines', '')}",
                f"- common resolutions: {memory.get('resolution_modes', '')}",
                f"- avoid guidance: {memory.get('avoid_guidance', '')}",
            ]
        )
    if isinstance(prose, dict):
        lines.extend(
            [
                "3. prose_tools:",
                f"- scene momentum: {prose.get('scene_momentum_check', '')}",
                f"- explanation density: {prose.get('explanation_density_check', '')}",
                f"- teen clarity: {prose.get('teen_clarity_check', '')}",
            ]
        )
    image_policy = report.get("image_anchor_policy", "")
    if image_policy:
        lines.append(f"4. image_anchor_extract: {image_policy}")
    return _compact_text("\n".join(lines), 4200)


def _page_tool_report(
    *,
    page_number: int,
    page_count: int,
    outline_page: dict[str, Any],
    page_continuity_state: dict[str, Any],
) -> str:
    """Build page-level deterministic tool hints from outline and continuity."""
    key_fields = {
        "page": f"{page_number}/{page_count}",
        "momentum_goal": outline_page.get("character_turn", ""),
        "plot_change": outline_page.get("plot_turn", ""),
        "risk_or_obstacle": outline_page.get("what_could_go_wrong", ""),
        "payoff_due": outline_page.get("payoff_from_previous_hook", ""),
        "threads_already_open": (page_continuity_state or {}).get("open_threads", []),
        "important_objects_seen": (page_continuity_state or {}).get("important_objects", []),
    }
    return _compact_text(
        "PAGE TOOL REPORT:\n"
        + json.dumps(key_fields, ensure_ascii=False, indent=2)
        + "\nUse this to move the scene forward. Do not re-teach old craft rules; "
        "if a rule is needed again, show its consequence in action.",
        1800,
    )


def _merge_story_memory_briefs(
    briefs: list[str],
    memories: list[dict[str, Any]],
) -> list[str]:
    """Append memory-derived briefs while preserving order and de-duplicating."""
    merged = list(briefs)
    seen = {b for b in merged if b}
    for memory in memories:
        brief = _story_memory_to_brief(memory)
        if brief and brief not in seen:
            merged.append(brief)
            seen.add(brief)
    return merged


def _safe_score(report: dict[str, Any]) -> float:
    """Extract a 0..1 score from an agent report."""
    try:
        return max(0.0, min(1.0, float(report.get("overall_score", 0.0))))
    except (TypeError, ValueError):
        return 0.0


def _outline_review_passed(report: dict[str, Any]) -> bool:
    """Return whether all outline specialist agents passed."""
    if not report:
        return False
    agents = report.get("agents", {})
    if not isinstance(agents, dict) or not agents:
        return False
    min_score = min(_safe_score(r) for r in agents.values() if isinstance(r, dict))
    explicit_fail = any(
        isinstance(r, dict) and r.get("passed") is False
        for r in agents.values()
    )
    return min_score >= 0.86 and not explicit_fail


def _outline_review_issues(report: dict[str, Any]) -> list[str]:
    """Flatten outline agent issues into plain strings."""
    issues: list[str] = []
    agents = report.get("agents", {}) if isinstance(report, dict) else {}
    if isinstance(agents, dict):
        for name, agent_report in agents.items():
            if not isinstance(agent_report, dict):
                continue
            for key in ("issues", "required_changes", "revision_suggestions"):
                values = agent_report.get(key, [])
                if isinstance(values, list):
                    for value in values:
                        text = _feedback_to_text(value)
                        if text:
                            issues.append(f"[{name}] {text}")
    return issues


def _outline_review_prompt(
    *,
    empire: Any,
    target_age: int,
    existing_story_briefs: str,
    outline_json: str,
) -> str:
    return OUTLINE_REVIEW_USER.format(
        empire_name=getattr(empire, "name", ""),
        time_period=getattr(empire, "time_period", ""),
        region=getattr(empire, "region", ""),
        overview=getattr(empire, "overview", ""),
        target_age=target_age,
        existing_story_briefs=existing_story_briefs,
        outline_json=outline_json,
    )


async def _run_outline_review_agents(
    *,
    gemini: GeminiClient,
    settings: Settings,
    empire: Any,
    target_age: int,
    existing_story_briefs: str,
    outline: dict[str, Any],
) -> dict[str, Any]:
    """Run specialist outline review agents in parallel."""
    outline_json = json.dumps(outline, ensure_ascii=False, indent=2)
    user_prompt = _outline_review_prompt(
        empire=empire,
        target_age=target_age,
        existing_story_briefs=existing_story_briefs,
        outline_json=outline_json,
    )
    agent_specs = [
        ("historian", OUTLINE_HISTORIAN_SYSTEM, 0.88),
        ("plot_architect", OUTLINE_PLOT_ARCHITECT_SYSTEM, 0.86),
        ("children_editor", OUTLINE_CHILDREN_EDITOR_SYSTEM, 0.88),
        ("uniqueness", OUTLINE_UNIQUENESS_SYSTEM, 0.90),
    ]

    async def _run(name: str, system_prompt: str, threshold: float) -> tuple[str, dict[str, Any]]:
        try:
            raw = await _generate_text_model(
                settings=settings,
                model=settings.qa_model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=settings.gemini_outline_review_temperature,
                max_tokens=settings.gemini_outline_review_max_tokens,
                response_mime_type="application/json",
                thinking_budget=settings.gemini_outline_review_thinking_budget,
                think=settings.qa_think,
            )
            parsed = _parse_json(raw)
            if parsed.get("_parse_fallback"):
                parsed = {
                    "overall_score": 0.0,
                    "passed": False,
                    "issues": ["Agent response was not valid JSON"],
                    "required_changes": ["Return parseable JSON on retry"],
                }
            score = _safe_score(parsed)
            parsed.setdefault("passed", score >= threshold)
            return name, parsed
        except Exception as e:
            logger.warning("outline_review.agent_failed", agent=name, error=str(e))
            return name, {
                "overall_score": 0.0,
                "passed": False,
                "issues": [f"{name} failed: {e}"],
                "required_changes": ["Retry or repair outline conservatively"],
            }

    results = await asyncio.gather(*[
        _run(name, system_prompt, threshold)
        for name, system_prompt, threshold in agent_specs
    ])
    agents = dict(results)
    scores = [_safe_score(report) for report in agents.values()]
    overall = sum(scores) / len(scores) if scores else 0.0
    return {
        "overall_score": round(overall, 4),
        "passed": all(report.get("passed") for report in agents.values()),
        "agents": agents,
    }


async def _generate_story_writer_json(
    *,
    settings: Settings,
    model: str | None = None,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    thinking_budget: int,
    think: bool = True,
    cache_context: str | None = None,
    cache_display_name: str | None = None,
) -> str:
    """Generate JSON with the configured model/provider.

    Gemini models can use Vertex-only features such as context caching and
    thinking budgets. Non-Gemini writer models are routed through
    ``StoryLLMClient``/Ollama and skip those Vertex-only options.
    """
    selected_model = model or settings.story_writer_model
    llm = StoryLLMClient(settings)
    output_system_prompt = system_prompt
    if not is_gemini_model(selected_model):
        output_system_prompt = (
            f"{system_prompt}\n\n"
            "STRUCTURED OUTPUT CONTRACT:\n"
            "- Return exactly one valid JSON object.\n"
            "- Use the exact key names requested by the user prompt; do not rename them.\n"
            "- For story outlines, the top-level keys must include title, subtitle, "
            "summary, story_bible, and pages. Do not use plot_pages, protagonist, "
            "central_conflict, or key_characters as substitutes for story_bible/pages.\n"
            "- Do not include markdown fences, commentary, analysis, or prose outside JSON."
        )
    response = await llm.write_story(
        system_prompt=output_system_prompt,
        user_prompt=user_prompt,
        model=selected_model,
        temperature=temperature,
        max_tokens=max_tokens,
        think=think,
        response_format="json",
        thinking_budget=thinking_budget,
        cache_context=cache_context if is_gemini_model(selected_model) else None,
        cache_display_name=cache_display_name if is_gemini_model(selected_model) else None,
    )
    return str(response.get("content", "") or "")


async def _generate_text_model(
    *,
    settings: Settings,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    response_mime_type: str = "application/json",
    thinking_budget: int = 0,
    think: bool = False,
    cache_context: str | None = None,
    cache_display_name: str | None = None,
) -> str:
    """Generate text from Gemini or Ollama based on the model name.

    Text-only control/evaluation calls use this so experiments can swap
    Gemini for another control model without accidentally sending an Ollama
    model name to Vertex. Multimodal image QA stays on Gemini separately.
    """
    if is_gemini_model(model):
        gemini = GeminiClient(settings)
        return await gemini.generate(
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            response_mime_type=response_mime_type,
            thinking_budget=thinking_budget if think else 0,
            cache_context=cache_context,
            cache_display_name=cache_display_name,
        )

    llm = StoryLLMClient(settings)
    ollama_system_prompt = system_prompt
    use_think = think
    if response_mime_type == "application/json":
        use_think = _structured_json_think_allowed(model, max_tokens, think)
        ollama_system_prompt = (
            f"{system_prompt}\n\n"
            "STRUCTURED OUTPUT CONTRACT:\n"
            "- Return exactly one valid JSON object.\n"
            "- Do not include markdown fences, commentary, analysis, or prose outside JSON.\n"
            "- Use double-quoted JSON strings and plain numbers/booleans.\n"
            "- Keep list items concise; prefer the 3-5 most important issues.\n"
            "- Do not include long strengths, essays, chain-of-thought, or repeated evidence.\n"
            "- If uncertain, still return the requested schema with conservative values."
        )
    response = await llm.write_story(
        system_prompt=ollama_system_prompt,
        user_prompt=user_prompt,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        think=use_think,
        response_format="json" if response_mime_type == "application/json" else None,
        thinking_budget=thinking_budget,
    )
    return str(response.get("content", "") or "")


def _coerce_outline_schema(outline: dict[str, Any], empire: Any) -> dict[str, Any]:
    """Coerce common alternate outline shapes into the pipeline schema.

    Some strong non-Gemini control models produce a narratively usable outline
    but rename required keys, e.g. ``plot_pages`` instead of ``pages`` or a
    top-level ``protagonist`` instead of ``story_bible.protagonist``. Preserve
    the model's story idea while normalizing only schema names.
    """
    if not isinstance(outline, dict):
        return outline

    coerced = dict(outline)
    if not isinstance(coerced.get("story_bible"), dict):
        protagonist = coerced.get("protagonist", {})
        if not isinstance(protagonist, dict):
            protagonist = {}
        key_characters = coerced.get("key_characters", [])
        relationships: list[str] = []
        named_entities: dict[str, str] = {}
        if isinstance(key_characters, list):
            for item in key_characters:
                if not isinstance(item, dict):
                    continue
                name = str(item.get("name") or "").strip()
                role = str(item.get("role") or "").strip()
                if name:
                    named_entities[name] = role or name
                    relationships.append(f"{name}: {role}" if role else name)
        central_conflict = str(coerced.get("central_conflict") or "").strip()
        inciting_incident = str(coerced.get("inciting_incident") or "").strip()
        ending_hook = str(coerced.get("ending_hook") or "").strip()
        protagonist_name = str(protagonist.get("name") or "the protagonist").strip()
        protagonist_role = str(protagonist.get("role") or "").strip()
        central_object = "central story object"
        lower_blob = json.dumps(coerced, ensure_ascii=False).lower()
        for candidate in ("lamp", "kettle", "stone", "record", "shell", "yazh", "basket", "seed", "jar"):
            if candidate in lower_blob:
                central_object = candidate
                break
        named_entities.setdefault("main_object", central_object)
        coerced["story_bible"] = {
            "protagonist": {
                "name": protagonist_name,
                "age": protagonist.get("age", 14),
                "role": protagonist_role or "young local helper",
                "want": protagonist.get("want") or coerced.get("inciting_incident", ""),
                "fear": protagonist.get("fear") or "failing the family obligation",
                "flaw": protagonist.get("flaw") or "rushes before understanding the whole problem",
                "growth": protagonist.get("growth") or "learns to solve the problem with care and restraint",
            },
            "important_relationships": relationships[:4] or [
                f"{protagonist_name} depends on family and local elders while solving the problem."
            ],
            "female_character_agency": (
                "A named female character notices, decides, or acts in a way that changes the solution."
            ),
            "historical_anchors": [
                f"{getattr(empire, 'name', 'The empire')} setting in {getattr(empire, 'region', '')}",
                f"Period frame: {getattr(empire, 'time_period', '')}",
                "local craft, household, temple, market, or record-keeping work",
                "Tamil-region material culture handled through visible tools and duties",
                "community obligations, family reputation, and supervised adult roles",
            ],
            "continuity_rules": [
                f"{protagonist_name} remains the central viewpoint character.",
                "The conflict stays local and plausible rather than becoming a royal conspiracy.",
                "Adults keep formal authority; the young protagonist contributes evidence or action.",
            ],
            "name_rationale": (
                "The names are invented but period-flavored for the Tamil/Pandya region; "
                "no specific etymology is claimed."
            ),
            "named_entities": named_entities,
            "thread_resolution": {
                "main_conflict": ending_hook or "Resolved on the final page through a local, supervised solution."
            },
            "uniqueness_strategy": "Uses a local everyday problem and avoids repeating the existing batch's main engines.",
            "story_engine": {
                "social_world": protagonist_role or "local Pandya community work",
                "conflict_engine": central_conflict or inciting_incident or "a local obligation goes wrong",
                "resolution_mode": "practical repair and negotiated responsibility",
                "authority_mode": "adults retain formal authority while the child helps reveal the solution",
                "similarity_risk": "avoid public proof-before-officials and repeated artisan-sabotage shape",
                "narrative_shape": "mystery",
                "narration_style": "brisk adventure",
            },
        }

    if not isinstance(coerced.get("pages"), list) or not coerced.get("pages"):
        source_pages = coerced.get("plot_pages") or coerced.get("page_breakdown") or []
        if isinstance(source_pages, list):
            pages: list[dict[str, Any]] = []
            for idx, item in enumerate(source_pages, start=1):
                if not isinstance(item, dict):
                    continue
                action = str(
                    item.get("scene_description")
                    or item.get("action")
                    or item.get("plot_turn")
                    or ""
                ).strip()
                page_number = item.get("page_number") or item.get("page") or item.get("number") or idx
                pages.append(
                    {
                        "page_number": int(page_number),
                        "scene_description": action,
                        "key_characters": item.get("key_characters") or [],
                        "what_could_go_wrong": item.get("what_could_go_wrong")
                        or "The plan can fail under social pressure, time pressure, or a practical obstacle.",
                        "emotional_tone": item.get("emotional_tone") or "tense",
                        "pacing": item.get("pacing") or "standard",
                        "historical_fact_woven_in": item.get("historical_fact_woven_in")
                        or "Use visible local material culture and period-plausible community duties.",
                        "character_turn": item.get("character_turn") or action,
                        "plot_turn": item.get("plot_turn") or action,
                        "payoff_from_previous_hook": item.get("payoff_from_previous_hook") or "",
                        "thread_resolution": item.get("thread_resolution") or "",
                    }
                )
            if pages:
                coerced["pages"] = pages

    return coerced


async def _repair_outline(
    *,
    gemini: GeminiClient,
    settings: Settings,
    empire: Any,
    existing_story_briefs: str,
    outline: dict[str, Any],
    validator_issues: list[str],
    outline_review: dict[str, Any],
) -> dict[str, Any] | None:
    """Ask Gemini to repair a flawed outline. Returns parsed outline or None."""
    try:
        raw = await _generate_story_writer_json(
            settings=settings,
            model=settings.outline_model,
            system_prompt=OUTLINE_REPAIR_SYSTEM,
            user_prompt=OUTLINE_REPAIR_USER.format(
                empire_name=getattr(empire, "name", ""),
                time_period=getattr(empire, "time_period", ""),
                region=getattr(empire, "region", ""),
                overview=getattr(empire, "overview", ""),
                existing_story_briefs=existing_story_briefs,
                outline_json=json.dumps(outline, ensure_ascii=False, indent=2),
                validator_issues="\n".join(f"- {issue}" for issue in validator_issues)
                or "(none)",
                agent_feedback=json.dumps(outline_review, ensure_ascii=False, indent=2),
            ),
            temperature=settings.outline_temperature,
            max_tokens=settings.outline_max_tokens,
            thinking_budget=settings.outline_thinking_budget,
            think=settings.outline_think,
        )
        repaired = _parse_json(raw)
        if not repaired.get("_parse_fallback"):
            repaired = _coerce_outline_schema(repaired, empire)
        if repaired.get("_parse_fallback"):
            return None
        if not isinstance(repaired.get("pages"), list) or not repaired.get("pages"):
            logger.warning("outline_repair.rejected", reason="missing_pages")
            return None
        if not isinstance(repaired.get("story_bible"), dict):
            logger.warning("outline_repair.rejected", reason="missing_story_bible")
            return None
        return repaired
    except Exception as e:
        logger.warning("outline_repair.failed", error=str(e))
        return None


def _extract_qa_content(response: dict[str, Any]) -> str:
    """Extract the text content from a QA response dict."""
    message = response.get("message", {})
    if isinstance(message, dict):
        return message.get("content", "") or ""
    return getattr(message, "content", "") or ""


def _qa_model_temperature(settings: Settings) -> float:
    return (
        settings.gemini_qa_temperature
        if is_gemini_model(settings.qa_model)
        else settings.qa_temperature
    )


def _image_qa_passes(reports: list[dict[str, Any]]) -> bool:
    """Check if image QA report meets the pass criteria."""
    if not reports:
        return False
    for report in reports:
        score = float(report.get("overall_score", 0))
        passed = report.get("passed", False)
        if score < 0.7 or not passed:
            return False
    return True


def _extract_page_number(issue: object) -> int | None:
    """Get page number from a QA issue dict."""
    if isinstance(issue, dict):
        pn = issue.get("page_number") or issue.get("page")
        if pn is not None:
            try:
                return int(pn)
            except (ValueError, TypeError):
                pass
        # Try parsing from a string like "Page 3"
        text = issue.get("note", "") or issue.get("issue", "") or issue.get("correction", "") or ""
        if isinstance(text, str):
            match = re.search(r"page\s+(\d+)", text, re.IGNORECASE)
            if match:
                return int(match.group(1))
    return None


def _collect_revision_suggestions(state: StoryState) -> list[str]:
    """Collect revision_suggestions from all QA reports."""
    suggestions: list[str] = []
    for report_key in (
        "historical_report",
        "tone_report",
        "coherence_report",
        "continuity_report",
        "literary_report",
        "adversarial_report",
    ):
        report = state.get(report_key, {}) or {}
        if isinstance(report, dict):
            revs = report.get("revision_suggestions", [])
            if isinstance(revs, list):
                suggestions.extend(revs)
    return suggestions


def _extract_page_level_issues(state: StoryState) -> dict[int, list[str]]:
    """Parse QA reports to collect page-level issues for targeted revision.

    Returns {page_index (1-based): [issue_strings]}.
    """
    page_issues: dict[int, list[str]] = {}
    pages = state.get("pages", [])
    half = max(1, len(pages) // 2)

    # Historical issues with page numbers
    historical = state.get("historical_report", {}) or {}
    if isinstance(historical, dict):
        categories = historical.get("categories", {})
        if isinstance(categories, dict):
            for cat_name, cat_data in categories.items():
                if not isinstance(cat_data, dict):
                    continue
                cat_issues = cat_data.get("issues", [])
                if not isinstance(cat_issues, list):
                    continue
                for issue in cat_issues:
                    pn = _extract_page_number(issue)
                    if pn is None:
                        continue
                    idx = pn - 1
                    if 0 <= idx < len(pages):
                        page_issues.setdefault(pn, []).append(
                            f"[Historical/{cat_name}] {_feedback_to_text(issue)}"
                        )

    # Literary and continuity reports also tag issues with page numbers;
    # dropping them meant craft problems never reached targeted revision.
    for report_key, label in (
        ("literary_report", "Literary"),
        ("continuity_report", "Continuity"),
        ("adversarial_report", "Editor"),
    ):
        report = state.get(report_key, {}) or {}
        if isinstance(report, dict):
            found = report.get("issues_found", [])
            if isinstance(found, list):
                for issue in found:
                    pn = _extract_page_number(issue)
                    if pn is None:
                        continue
                    idx = pn - 1
                    if 0 <= idx < len(pages):
                        page_issues.setdefault(pn, []).append(
                            f"[{label}] {_feedback_to_text(issue)}"
                        )

    # Banned words sweep on first half of pages
    for page in pages[:half]:
        pn = page.number
        lower = page.content.lower()
        for phrase in _BANNED_AI_PHRASES:
            if phrase.strip().lower() in lower:
                page_issues.setdefault(pn, []).append(
                    f"[Tone] Banned AI phrase found: '{phrase}'"
                )
                break

    # Revision suggestions per page if no specific issues found
    suggestions = _collect_revision_suggestions(state)
    if suggestions and not page_issues:
        for page in pages:
            pn = page.number
            page_issues.setdefault(pn, []).extend(suggestions[:2])

    return page_issues


def _is_female_name(name: str) -> bool:
    """Crude heuristic: common feminine name endings/patterns in Indian languages."""
    lower = name.lower().strip()
    feminine_indicators = (
        "devi", "amma", "bai", "vati", "rani", "kumari", "a", "i",
    )
    return any(lower.endswith(suffix) for suffix in feminine_indicators)


def _has_female_in_description(desc: str) -> bool:
    """Check if description mentions female-gendered terms."""
    lower = desc.lower()
    female_terms = (
        "woman", "women", "mother", "sister", "daughter", "queen",
        "goddess", "female", "lady", "girl", "sultana", "devi",
        "matron", "midwife", "weaver woman", "dancer",
    )
    return any(term in lower for term in female_terms)


def _fallback_image_prompt(empire: Any, page: Page) -> str:
    """Generate a simple grounded storybook image prompt from page content."""
    empire_name = getattr(empire, "name", "") if hasattr(empire, "name") else str(empire)
    # Use more of the page content for better scene relevance
    words = page.content.split()
    excerpt = " ".join(words[:120])
    return (
        f"Grounded Indian historical fiction book illustration, painterly hand-drawn style, "
        f"warm muted earth tones, soft natural light, visible brushwork, matte paper texture, "
        f"exact page scene only, based strictly on {empire_name} material culture, "
        f"NOT a photograph, NOT photorealistic, NOT cinematic, NOT glossy digital art. "
        f"Scene from {empire_name}: {excerpt}. Exact page moment only, period-grounded garments "
        f"and tools, no text, no ornate borders, no generic village classroom, "
        f"no palace or court unless stated, no extra background figures."
    )


# ---------------------------------------------------------------------------
# Node Functions
# ---------------------------------------------------------------------------


async def load_empire(state: StoryState) -> dict[str, Any]:
    """Load the empire document and existing stories for uniqueness checks."""
    empire_id = state["empire_id"]
    logger.info("load_empire.start", empire_id=empire_id)

    settings = get_settings()
    firestore = FirestoreService(settings)

    empire = await firestore.get_empire(empire_id)
    if empire is None:
        error_msg = f"Empire '{empire_id}' not found"
        logger.error("load_empire.not_found", empire_id=empire_id)
        return {"empire": None, "generation_status": "failed", "error": error_msg}

    # Load existing stories for dedup/uniqueness
    existing_briefs = list(state.get("existing_story_briefs", []))
    existing_memories: list[dict[str, Any]] = []
    try:
        stories, _ = await firestore.list_stories_by_empire(empire_id, limit=200)
        for story in stories:
            brief = _story_to_brief(story)
            if brief and brief not in existing_briefs:
                existing_briefs.append(brief)
    except Exception:
        logger.warning("load_empire.existing_stories_failed", exc_info=True)
    try:
        empire_memories = await firestore.list_story_memories_by_empire(
            empire_id,
            limit=settings.story_memory_limit_per_empire,
        )
        global_memories = await firestore.list_story_memories(
            limit=settings.story_memory_global_limit,
        )
        by_key: dict[str, dict[str, Any]] = {}
        for memory in [*empire_memories, *global_memories]:
            key = str(memory.get("story_id") or memory.get("id") or len(by_key))
            by_key[key] = memory
        existing_memories = list(by_key.values())
        existing_briefs = _merge_story_memory_briefs(existing_briefs, existing_memories)
    except Exception:
        logger.warning("load_empire.story_memories_failed", exc_info=True)

    logger.info(
        "load_empire.done",
        empire_id=empire_id,
        empire_name=empire.name,
        existing_stories=len(existing_briefs),
        existing_memories=len(existing_memories),
    )
    return {
        "empire": empire,
        "existing_story_briefs": existing_briefs,
        "existing_story_memories": existing_memories,
        "generation_status": "generating",
    }


def _empire_grounding(empire: Any) -> dict[str, str]:
    """Fact-sheet grounding fields with safe fallbacks for older empire docs."""

    def _field(name: str, fallback: str) -> str:
        value = getattr(empire, name, None)
        text = value.strip() if isinstance(value, str) else ""
        return text or fallback

    menu = getattr(empire, "settings_menu", None) or []
    menu_lines = "\n".join(f"- {str(item).strip()}" for item in menu if str(item).strip())
    return {
        "period_context": _field(
            "period_context",
            "(none on file — stay conservative; do not invent precise period claims)",
        ),
        "material_culture": _field(
            "material_culture",
            "(none on file — keep dress, tools, and objects conservative)",
        ),
        "sensory_texture": _field(
            "sensory_texture",
            "(none on file — use restrained, period-safe sensory detail)",
        ),
        "speech_texture": _field(
            "speech_texture",
            "(none on file — plain respectful address; no modern idiom)",
        ),
        "settings_menu": menu_lines
        or "- (no menu on file — invent varied, period-plausible everyday milieus)",
    }


def _outline_cache_context(
    *,
    empire_name: str,
    time_period: str,
    region: str,
    capital: str,
    overview: str,
    tags: str,
    target_age: int,
    genre: str,
    page_count_min: int,
    page_count_max: int,
    grounding: dict[str, str],
) -> str:
    """Stable outline instructions and empire facts suitable for context caching."""
    return STORY_OUTLINE_PROMPT.format(
        empire_name=empire_name,
        time_period=time_period,
        region=region,
        capital=capital,
        overview=overview,
        period_context=grounding["period_context"],
        material_culture=grounding["material_culture"],
        settings_menu=grounding["settings_menu"],
        tags=tags,
        target_age=target_age,
        genre=genre,
        existing_story_briefs=(
            "(provided in the live request for each story; treat this placeholder "
            "as instructions, not as an existing story)"
        ),
        diversity_guidance=(
            "(provided in the live request for each story; do not choose a plot "
            "until reading it)"
        ),
        page_count_min=page_count_min,
        page_count_max=page_count_max,
        page_count_preference="(provided in the live request for this story)",
        page_count_distribution="(provided in the live request for this story)",
    )


def _outline_live_prompt(
    *,
    empire_name: str,
    existing_briefs: str,
    diversity_guidance: str,
    page_count_preference: str,
    page_count_distribution: str,
    tool_report: str,
) -> str:
    """Dynamic outline prompt. Stable rules and empire facts are in cache."""
    return f"""Create a detailed outline for one NEW historical fiction story about the {empire_name}.

Use the cached empire facts, story rules, naming rules, structure rules, schema,
and historical-safety requirements. Before choosing a plot, read the dynamic
library memory below and avoid repeating it.

{tool_report}

EXISTING STORY BRIEFS TO AVOID REPEATING:
{existing_briefs}

BATCH DIVERSITY GUIDANCE:
{diversity_guidance}

PAGE COUNT GUIDANCE FOR THIS STORY:
- Preferred length: {page_count_preference}.
- Existing library page-count distribution:
{page_count_distribution}
- Choose the natural number of pages inside the cached allowed range.
- Do not default to 8 pages if another count fits the story better.

Return valid JSON only in the exact schema described in the cached instructions.
"""


def _page_cache_context(
    *,
    page_count: int,
    title: str,
    empire_name: str,
    summary: str,
    story_bible_json: str,
    grounding: dict[str, str],
    story_tool_report: str,
) -> str:
    """Stable per-story page-writing context suitable for Gemini caching."""
    return STORY_PAGE_PROMPT.format(
        page_number="(provided in the live request)",
        title=title,
        empire_name=empire_name,
        summary=summary,
        story_bible=story_bible_json,
        scene_description="(provided in the live request)",
        key_characters="(provided in the live request)",
        emotional_tone="(provided in the live request)",
        historical_fact="(provided in the live request)",
        character_turn="(provided in the live request)",
        plot_turn="(provided in the live request)",
        payoff_from_previous_hook="(provided in the live request)",
        story_so_far="(provided in the live request)",
        continuity_state="(provided in the live request)",
        period_context=grounding["period_context"],
        material_culture=grounding["material_culture"],
        sensory_texture=grounding["sensory_texture"],
        speech_texture=grounding["speech_texture"],
        page_target_min_words="(provided in the live request)",
        page_target_max_words="(provided in the live request)",
    ) + (
        f"\n\nTOTAL PAGES IN THIS STORY: {page_count}\n"
        f"\n{story_tool_report}\n"
    )


def _page_live_prompt(
    *,
    page_number: int,
    page_count: int,
    title: str,
    empire_name: str,
    scene_description: str,
    key_characters: str,
    emotional_tone: str,
    historical_fact: str,
    character_turn: str,
    plot_turn: str,
    payoff_from_previous_hook: str,
    story_so_far: str,
    continuity_state: str,
    page_tool_report: str,
    target_min: int,
    target_max: int,
) -> str:
    """Dynamic page prompt. Stable story facts and craft rules are in cache."""
    return f"""Write page {page_number} of {page_count} for "{title}" about the {empire_name}.

Use the cached story summary, story bible, period grounding, scene-craft rules,
and continuity requirements. This live request contains only the current page
brief and the already-written pages.

THIS PAGE'S BRIEF (private scaffolding; never quote it):
Scene: {scene_description}
Characters: {key_characters}
Tone: {emotional_tone}
Historical fact to weave in: {historical_fact}
Character turn: {character_turn}
Plot turn: {plot_turn}
Payoff from previous hook: {payoff_from_previous_hook}

THE STORY SO FAR — actual pages the reader has already read:
{story_so_far}

CONTINUITY STATE:
{continuity_state}

{page_tool_report}

WORD TARGET: Aim for {target_min}-{target_max} words. Prefer a complete, vivid
scene over padding.

Respond with the page prose only. Do not wrap it in JSON. Do not include a title,
analysis, bullet list, markdown, or commentary.
"""


async def generate_outline(state: StoryState) -> dict[str, Any]:
    """Generate the story outline using the story writer model."""
    empire = state.get("empire")
    if empire is None:
        return {"error": "Empire not loaded", "generation_status": "failed"}

    settings = get_settings()
    gemini = GeminiClient(settings)

    empire_name = empire.name
    time_period = empire.time_period
    region = empire.region
    capital = ", ".join(empire.capital) if empire.capital else "unknown"
    overview = empire.overview
    tags = ", ".join(empire.tags) if empire.tags else "historical fiction"
    target_age = state["target_age"]
    genre = ", ".join(state["genre_tags"])
    existing_story_briefs_raw = state.get("existing_story_briefs", [])
    existing_briefs = _format_existing_story_briefs(existing_story_briefs_raw)
    diversity_guidance = _build_diversity_guidance(existing_story_briefs_raw)
    page_count_distribution = _page_count_distribution(
        state.get("existing_story_memories", [])
    )
    page_count_preference = (
        str(state["target_page_count"])
        if state.get("target_page_count")
        else f"{settings.story_page_count or 'flexible'}"
    )

    grounding = _empire_grounding(empire)
    tool_reports = _build_story_tool_report(
        grounding=grounding,
        existing_story_briefs=existing_story_briefs_raw,
        existing_story_memories=state.get("existing_story_memories", []),
        diversity_guidance=diversity_guidance,
        page_count_distribution=page_count_distribution,
    )
    tool_report_text = _format_story_tool_report(tool_reports)
    cache_context = _outline_cache_context(
        empire_name=empire_name,
        time_period=time_period,
        region=region,
        capital=capital,
        overview=overview,
        tags=tags,
        target_age=target_age,
        genre=genre,
        page_count_min=state["page_count_min"],
        page_count_max=state["page_count_max"],
        grounding=grounding,
    )
    user_prompt = _outline_live_prompt(
        empire_name=empire_name,
        existing_briefs=existing_briefs,
        diversity_guidance=diversity_guidance,
        page_count_preference=page_count_preference,
        page_count_distribution=page_count_distribution,
        tool_report=tool_report_text,
    )

    logger.info("generate_outline.start", empire_name=empire_name)

    raw_content = ""
    try:
        raw_content = await _generate_story_writer_json(
            settings=settings,
            model=settings.outline_model,
            system_prompt=STORY_WRITER_SYSTEM,
            user_prompt=user_prompt,
            temperature=settings.outline_temperature,
            max_tokens=settings.outline_max_tokens,
            thinking_budget=settings.outline_thinking_budget,
            think=settings.outline_think,
            cache_context=cache_context,
            cache_display_name=f"outline-{getattr(empire, 'id', empire_name)}",
        )
        outline = _parse_json(raw_content)
        if not outline.get("_parse_fallback"):
            outline = _coerce_outline_schema(outline, empire)

        if outline.get("_parse_fallback"):
            logger.error("generate_outline.parse_failed", raw_length=len(raw_content))
            return {
                "error": "Failed to parse outline JSON from model response",
                "outline_raw_excerpt": raw_content[:4000],
                "outline_raw_length": len(raw_content),
                "generation_status": "failed",
            }

        outline_review: dict[str, Any] = {}
        quality_issues: list[str] = []
        max_outline_repairs = settings.story_outline_review_max_revisions
        for repair_attempt in range(max_outline_repairs + 1):
            quality_issues = _outline_quality_issues(
                outline,
                empire=empire,
                page_count_min=state["page_count_min"],
                page_count_max=state["page_count_max"],
                existing_story_briefs=state.get("existing_story_briefs"),
                existing_story_memories=state.get("existing_story_memories"),
            )
            outline_review = await _run_outline_review_agents(
                gemini=gemini,
                settings=settings,
                empire=empire,
                target_age=target_age,
                existing_story_briefs=existing_briefs,
                outline=outline,
            )
            review_issues = _outline_review_issues(outline_review)
            passed_review = _outline_review_passed(outline_review)
            if not quality_issues and passed_review:
                break

            logger.warning(
                "generate_outline.review_issues",
                repair_attempt=repair_attempt,
                validator_issues=len(quality_issues),
                agent_issues=len(review_issues),
                review_score=outline_review.get("overall_score", 0.0),
            )
            if repair_attempt >= max_outline_repairs:
                break
            repaired = await _repair_outline(
                gemini=gemini,
                settings=settings,
                empire=empire,
                existing_story_briefs=existing_briefs,
                outline=outline,
                validator_issues=quality_issues,
                outline_review=outline_review,
            )
            if repaired is None:
                break
            outline = repaired

        outline = _clean_outline_text_values(outline, empire=empire)
        quality_issues = _outline_quality_issues(
            outline,
            empire=empire,
            page_count_min=state["page_count_min"],
            page_count_max=state["page_count_max"],
            existing_story_briefs=state.get("existing_story_briefs"),
            existing_story_memories=state.get("existing_story_memories"),
        )
        critical_issues = [
            issue for issue in quality_issues if issue.startswith("CRITICAL:")
        ]
        if critical_issues:
            logger.error(
                "generate_outline.critical_issues",
                issues=critical_issues,
            )
            return {
                "error": "Outline failed critical quality checks: " + "; ".join(critical_issues),
                "generation_status": "failed",
            }

        story_id = str(uuid.uuid4())
        title = _clean_metadata_text(outline.get("title", "Untitled Story"), empire=empire)
        subtitle = _clean_metadata_text(outline.get("subtitle", ""), empire=empire)
        summary = _clean_metadata_text(outline.get("summary", ""), empire=empire)
        story_bible = outline.get("story_bible", {})
        story_engine = story_bible.get("story_engine", {}) if isinstance(story_bible, dict) else {}

        logger.info(
            "generate_outline.done",
            story_id=story_id,
            title=title,
            pages=len(outline.get("pages", [])),
            quality_issues=len(quality_issues),
        )

        return {
            "story_id": story_id,
            "title": title,
            "subtitle": subtitle,
            "summary": summary,
            "story_bible": story_bible,
            "story_engine": story_engine if isinstance(story_engine, dict) else {},
            "quality_issues": quality_issues,
            "tool_reports": tool_reports,
            "tool_report_text": tool_report_text,
            "outline_review": outline_review,
            "outline": json.dumps(outline, ensure_ascii=False),
            "generation_status": "generating",
            "error": None,
        }

    except Exception as e:
        logger.error("generate_outline.error", exc_info=True)
        return {
            "error": f"Outline generation failed: {e}",
            "outline_raw_excerpt": raw_content[:4000],
            "outline_raw_length": len(raw_content),
            "generation_status": "failed",
        }


async def write_pages(state: StoryState) -> dict[str, Any]:
    """Write story pages based on the generated outline."""
    empire = state.get("empire")
    if empire is None:
        return {"error": "Empire not loaded", "generation_status": "failed"}

    outline_str = state.get("outline", "")
    if not outline_str:
        return {"error": "No outline available", "generation_status": "failed"}

    outline = _parse_json(outline_str)
    if isinstance(outline, list):
        outline_pages = outline
    elif isinstance(outline, dict):
        if outline.get("_parse_fallback"):
            return {"error": "Failed to parse outline", "generation_status": "failed"}
        outline_pages = outline.get("pages", [])
    else:
        return {"error": "Invalid outline format", "generation_status": "failed"}

    if not outline_pages:
        return {"error": "Outline has no pages", "generation_status": "failed"}

    settings = get_settings()
    llm = StoryLLMClient(settings)
    title = state.get("title", "Untitled")
    empire_name = empire.name
    summary = state.get("summary", "")
    story_bible = state.get("story_bible", {}) or {}
    story_bible_json = json.dumps(story_bible, ensure_ascii=False, indent=2)

    page_min_words = state["page_min_words"]
    page_target_min = state["page_target_min_words"]
    page_target_max = state["page_target_max_words"]
    page_max_words = state["page_max_words"]
    hard_max = _hard_page_max_words(page_max_words)

    pages: list[Page] = []
    page_continuity_state = dict(state.get("page_continuity_state", {}) or {})
    grounding = _empire_grounding(empire)
    page_cache_context = _page_cache_context(
        page_count=len(outline_pages),
        title=title,
        empire_name=empire_name,
        summary=summary,
        story_bible_json=story_bible_json,
        grounding=grounding,
        story_tool_report=state.get("tool_report_text", ""),
    )

    for i, outline_page in enumerate(outline_pages):
        if not isinstance(outline_page, dict):
            continue

        page_number = i + 1
        scene_desc = _outline_text(outline_page.get("scene_description"))
        key_chars = outline_page.get("key_characters", [])
        key_chars_str = ", ".join(_outline_text(item) for item in key_chars) if isinstance(key_chars, list) else _outline_text(key_chars)
        emotional_tone = _outline_text(outline_page.get("emotional_tone") or "neutral")
        historical_fact = _outline_text(outline_page.get("historical_fact_woven_in"))
        character_turn = _outline_text(outline_page.get("character_turn"))
        plot_turn = _outline_text(outline_page.get("plot_turn"))
        payoff = _outline_text(outline_page.get("payoff_from_previous_hook"))

        # Per-page pacing from the outline: turn/climax pages may run short and
        # punchy, immersion pages long. Bounds stay inside the validator's hard
        # floor/ceiling, so no downstream check changes.
        pacing = str(outline_page.get("pacing", "") or "standard").strip().lower()
        if pacing == "brief":
            # Keep the target floor above the validator's hard floor so a
            # modest undershoot doesn't land the page out of bounds.
            target_min = page_min_words + 50
            target_max = max(page_min_words + 150, 550)
        elif pacing == "expansive":
            target_min = max(page_target_min, 700)
            target_max = min(1100, page_max_words)
        else:
            target_min, target_max = page_target_min, page_target_max

        user_prompt = _page_live_prompt(
            page_number=page_number,
            page_count=len(outline_pages),
            title=title,
            empire_name=empire_name,
            scene_description=scene_desc,
            key_characters=key_chars_str,
            emotional_tone=emotional_tone,
            historical_fact=historical_fact,
            character_turn=character_turn,
            plot_turn=plot_turn,
            payoff_from_previous_hook=payoff,
            story_so_far=_story_so_far(pages),
            continuity_state=_format_page_continuity_state(page_continuity_state),
            page_tool_report=_page_tool_report(
                page_number=page_number,
                page_count=len(outline_pages),
                outline_page=outline_page,
                page_continuity_state=page_continuity_state,
            ),
            target_min=target_min,
            target_max=target_max,
        )

        logger.info("write_pages.page", page=page_number, total=len(outline_pages))

        best_content = ""
        best_error: str | None = None
        fallback_content = ""

        for attempt in range(2):
            try:
                response = await llm.write_page(
                    system_prompt=STORY_PAGE_SYSTEM,
                    user_prompt=user_prompt,
                    think=settings.page_writer_think,
                    cache_context=page_cache_context,
                    cache_display_name=f"pages-{state.get('story_id') or title}",
                )
                raw = str(response.get("content", "") or "")
                page_content = _extract_page_text(raw)

                if not page_content:
                    best_error = f"empty response on attempt {attempt + 1}"
                    logger.warning("write_pages.empty", page=page_number, attempt=attempt + 1)
                    continue

                content = _clean_page_content(page_content, empire=empire)
                word_count = len(content.split())

                # Handle token truncation
                done_reason = response.get("raw_response", {}).get("done_reason", "")
                if done_reason == "length":
                    logger.info(
                        "write_pages.truncated",
                        page=page_number,
                        words=word_count,
                        attempt=attempt + 1,
                    )
                    content, cont_error = await _continue_truncated_page(
                        llm=llm,
                        title=title,
                        page_number=page_number,
                        content_so_far=content,
                        page_target_max_words=page_target_max,
                        page_max_words=hard_max,
                    )
                    if cont_error:
                        logger.warning("write_pages.continuation_failed", error=cont_error)
                    word_count = len(content.split())

                # Quality checks
                quality_issues = _page_quality_issues(
                    content=content,
                    word_count=word_count,
                    page_number=page_number,
                    min_words=page_min_words,
                    max_words=hard_max,
                    previous_pages=pages,
                    story_bible=story_bible,
                )

                if quality_issues:
                    issue_text = "\n".join(f"- {issue}" for issue in quality_issues)
                    if attempt < 1:
                        # Keep this draft: if the rewrite comes back empty or
                        # broken, an imperfect page beats a placeholder that
                        # fails the whole story downstream.
                        fallback_content = content
                        user_prompt = (
                            f"{user_prompt}\n\nQUALITY FEEDBACK (attempt {attempt + 1}/2):\n"
                            f"{issue_text}\n\nPlease rewrite the page addressing each issue above."
                        )
                        logger.info(
                            "write_pages.retry",
                            page=page_number,
                            attempt=attempt + 1,
                            issues=len(quality_issues),
                        )
                        continue
                    else:
                        logger.warning(
                            "write_pages.quality_issues_remaining",
                            page=page_number,
                            issues=len(quality_issues),
                        )
                        best_error = "; ".join(quality_issues)

                if content:
                    best_content = content
                    break

            except Exception as e:
                best_error = f"error on attempt {attempt + 1}: {e}"
                logger.warning("write_pages.error", page=page_number, attempt=attempt + 1, error=str(e))
                if attempt < 1:
                    await asyncio.sleep(1)
                continue

        if not best_content and fallback_content:
            logger.warning(
                "write_pages.using_fallback_draft",
                page=page_number,
                error=best_error,
            )
            best_content = fallback_content
        if not best_content:
            best_content = f"[Page {page_number} could not be generated: {best_error}]"
        else:
            # Both attempts can come up short (endings especially run brief).
            # Extend in place rather than letting the validator kill the run.
            for _ in range(2):
                if len(best_content.split()) >= page_min_words:
                    break
                extended, extend_error = await _extend_short_page(
                    llm=llm,
                    title=title,
                    page_number=page_number,
                    content_so_far=best_content,
                    page_target_min_words=target_min,
                )
                if extend_error:
                    logger.warning(
                        "write_pages.extend_failed",
                        page=page_number,
                        error=extend_error,
                    )
                    break
                if len(extended.split()) <= len(best_content.split()):
                    break
                logger.info(
                    "write_pages.extended_short_page",
                    page=page_number,
                    words_before=len(best_content.split()),
                    words_after=len(extended.split()),
                )
                best_content = extended

        page = Page(
            number=page_number,
            content=best_content,
            word_count=len(best_content.split()),
        )
        pages.append(page)
        page_continuity_state = _update_page_continuity_state(
            page_continuity_state,
            page_number=page_number,
            outline_page=outline_page,
            page_content=best_content,
        )

        # Save partial checkpoint
        _write_partial_checkpoint(state, pages)

        # Minimal yield between pages to keep event loop responsive
        if i < len(outline_pages) - 1:
            await asyncio.sleep(0)

    logger.info("write_pages.done", total_pages=len(pages))

    return {
        "pages": pages,
        "page_continuity_state": page_continuity_state,
        "generation_status": "generating",
        "error": None,
    }


async def content_validator(state: StoryState) -> dict[str, Any]:
    """Validate page count and per-page word counts."""
    pages = state.get("pages", [])
    settings = get_settings()

    issues: list[str] = []
    word_counts: dict[int, int] = {}

    # Page count check
    page_count = len(pages)
    if page_count < state["page_count_min"]:
        issues.append(
            f"Story has {page_count} pages, minimum is {state['page_count_min']}"
        )
    if page_count > state["page_count_max"]:
        issues.append(
            f"Story has {page_count} pages, maximum is {state['page_count_max']}"
        )

    # Per-page word counts
    for page in pages:
        wc = page.word_count or len(page.content.split())
        word_counts[page.number] = wc
        if wc < state["page_min_words"]:
            issues.append(
                f"Page {page.number}: {wc} words (min {state['page_min_words']})"
            )
        soft_max = _hard_page_max_words(state["page_max_words"])
        if wc > soft_max:
            issues.append(
                f"Page {page.number}: {wc} words (hard max {soft_max})"
            )

    # Story bible sweep is advisory. Fiction pages can satisfy a bible element
    # through paraphrase, changed wording, or scene implication; exact keyword
    # misses should inform QA/revision, not hard-fail an otherwise complete story.
    story_bible = state.get("story_bible", {})
    bible_result = _story_bible_sweep(pages, story_bible)
    bible_issues = bible_result.get("issues", [])

    full_story_text = "\n\n".join(page.content for page in pages)
    quality_issues = find_youth_authority_reward(full_story_text)
    quality_issues.extend(find_modern_voice_issues(full_story_text))
    quality_issues.extend(find_stock_idioms(full_story_text))
    quality_issues.extend(find_dialogue_tag_tics(full_story_text))
    quality_issues.extend(find_awkward_generated_diction(full_story_text))
    quality_issues.extend(find_explanation_density_issues(full_story_text))
    quality_issues.extend(find_teen_clarity_issues(full_story_text))
    repeated_phrases = find_repeated_phrases(
        full_story_text,
        min_count=settings.story_phrase_repeat_limit,
    )
    for phrase, count in repeated_phrases.items():
        quality_issues.append(
            f"Repeated phrase appears {count} times: '{phrase}'"
        )
    ai_prose_report = find_ai_prose_issues(
        full_story_text,
        repeated_phrase_min=settings.story_phrase_repeat_limit,
    )
    for issue in ai_prose_report.get("hard", []):
        quality_issues.append(f"AI prose hard: {issue}")
    for issue in ai_prose_report.get("advisory", []):
        quality_issues.append(f"AI prose advisory: {issue}")
    quality_issues = list(dict.fromkeys(quality_issues))
    hard_quality_issues = [
        issue for issue in quality_issues if issue.startswith("Implausible youth reward:")
    ]
    issues.extend(hard_quality_issues)

    # Categorize issues for monitoring
    # These are counts of validation *issues* per category, not story totals —
    # named with an _issues suffix so the log line can't be misread as "the
    # story has 0 words / 0 pages".
    issue_categories: dict[str, int] = {
        "page_count_issues": 0,
        "word_count_issues": 0,
        "bible_sweep_issues": 0,
        "quality_issues_count": 0,
    }
    for issue in issues:
        if "pages, minimum" in issue or "pages, maximum" in issue:
            issue_categories["page_count_issues"] += 1
        elif "words (min" in issue or "words (hard max" in issue:
            issue_categories["word_count_issues"] += 1
    issue_categories["bible_sweep_issues"] = len(bible_issues)
    issue_categories["quality_issues_count"] = len(quality_issues)

    content_valid = len(issues) == 0
    logger.info(
        "content_validator.done",
        valid=content_valid,
        issues=len(issues),
        **issue_categories,
        **bible_result.get("metrics", {}),
    )

    return {
        "content_valid": content_valid,
        "content_report": {
            "issues": issues,
            "advisory_issues": [
                *bible_issues,
                *[
                    issue
                    for issue in quality_issues
                    if issue not in hard_quality_issues
                ],
            ],
            "quality_issues": quality_issues,
            "ai_prose_report": ai_prose_report,
            "bible_metrics": bible_result.get("metrics", {}),
        },
        "quality_issues": quality_issues,
        "generation_status": "content_validated",
    }


async def _run_qa(
    state: StoryState,
    system_prompt: str,
    user_prompt_template: str,
    report_key: str,
    score_key: str,
    label: str,
) -> dict[str, Any]:
    """Shared QA execution pattern used by historical_qa, tone_qa, coherence_qa."""
    settings = get_settings()
    gemini = GeminiClient(settings)

    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    time_period = getattr(empire, "time_period", "") if empire else ""
    title = state.get("title", "")
    summary = state.get("summary", "")
    target_age = state.get("target_age", 14)

    # Build full text from pages
    pages = state.get("pages", [])
    full_text_parts: list[str] = []
    total_words = 0
    for page in pages:
        if total_words >= 25000:
            break
        full_text_parts.append(f"--- PAGE {page.number} ---\n{page.content}")
        total_words += len(page.content.split())
    full_text = "\n\n".join(full_text_parts)

    user_prompt = user_prompt_template.format(
        empire_name=empire_name,
        time_period=time_period,
        title=title,
        summary=summary,
        full_text=full_text,
        target_age=target_age,
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    report: dict[str, Any] = {}
    score = 0.0

    for attempt in range(3):
        try:
            content = await _generate_text_model(
                settings=settings,
                model=settings.qa_model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=_qa_model_temperature(settings),
                max_tokens=settings.gemini_qa_max_tokens,
                response_mime_type="application/json",
                thinking_budget=settings.gemini_qa_thinking_budget,
                think=settings.qa_think,
            )
            report = _parse_json(content)

            if report.get("_parse_fallback"):
                score = 0.0
                logger.warning(f"{label}.parse_failed", attempt=attempt + 1)
                await asyncio.sleep(2)
                continue

            score = float(report.get("overall_score", 0))
            if score > 0.0:
                break

            logger.warning(f"{label}.zero_score", attempt=attempt + 1)
            await asyncio.sleep(2)

        except Exception as e:
            logger.error(f"{label}.error", attempt=attempt + 1, error=str(e))
            if attempt < 2:
                await asyncio.sleep(3)
            continue

    logger.info(f"{label}.done", score=score)

    return {report_key: report, score_key: score}


async def historical_qa(state: StoryState) -> dict[str, Any]:
    """Run historical accuracy QA agent."""
    return await _run_qa(
        state,
        QA_HISTORICAL_SYSTEM,
        QA_HISTORICAL_USER,
        "historical_report",
        "historical_score",
        "historical_qa",
    )


async def tone_qa(state: StoryState) -> dict[str, Any]:
    """Run tone and age-appropriateness QA agent."""
    return await _run_qa(
        state,
        QA_TONE_SYSTEM,
        QA_TONE_USER,
        "tone_report",
        "tone_score",
        "tone_qa",
    )


async def coherence_qa(state: StoryState) -> dict[str, Any]:
    """Run narrative coherence QA agent."""
    return await _run_qa(
        state,
        QA_COHERENCE_SYSTEM,
        QA_COHERENCE_USER,
        "coherence_report",
        "coherence_score",
        "coherence_qa",
    )


async def literary_qa(state: StoryState) -> dict[str, Any]:
    """Run literary quality and child-appeal QA agent."""
    return await _run_qa(
        state,
        QA_LITERARY_SYSTEM,
        QA_LITERARY_USER,
        "literary_report",
        "literary_score",
        "literary_qa",
    )


async def adversarial_editor_qa(state: StoryState) -> dict[str, Any]:
    """Cold-read hostile-editor pass: prose only, no bible or summary.

    Advisory — feeds page-level issues and the story doctor, but never the
    weighted QA score or pass gate, so scores stay comparable across batches.
    """
    settings = get_settings()
    gemini = GeminiClient(settings)

    title = state.get("title", "")
    target_age = state.get("target_age", 14)

    pages = state.get("pages", [])
    full_text_parts: list[str] = []
    total_words = 0
    for page in pages:
        if total_words >= 25000:
            break
        full_text_parts.append(f"--- PAGE {page.number} ---\n{page.content}")
        total_words += len(page.content.split())
    full_text = "\n\n".join(full_text_parts)

    user_prompt = ADVERSARIAL_EDITOR_USER.format(
        title=title,
        target_age=target_age,
        full_text=full_text,
    )

    messages = [
        {"role": "system", "content": ADVERSARIAL_EDITOR_SYSTEM},
        {"role": "user", "content": user_prompt},
    ]

    prior_score = float(state.get("adversarial_score", 0.0) or 0.0)
    report: dict[str, Any] = {}

    for attempt in range(3):
        try:
            content = await _generate_text_model(
                settings=settings,
                model=settings.qa_model,
                system_prompt=ADVERSARIAL_EDITOR_SYSTEM,
                user_prompt=user_prompt,
                temperature=settings.gemini_adversarial_temperature,
                max_tokens=settings.gemini_adversarial_max_tokens,
                response_mime_type="application/json",
                thinking_budget=settings.gemini_adversarial_thinking_budget,
                think=settings.qa_think,
            )
            report = _parse_json(content)

            if report.get("_parse_fallback"):
                logger.warning("adversarial_editor.parse_failed", attempt=attempt + 1)
                await asyncio.sleep(2)
                continue

            score = float(report.get("overall_score", 0))
            logger.info(
                "adversarial_editor.done",
                score=score,
                issues=len(report.get("issues_found", []) or []),
                worst_habit=report.get("worst_habit", ""),
            )
            return {"adversarial_report": report, "adversarial_score": score}
        except Exception as e:
            logger.error("adversarial_editor.error", attempt=attempt + 1, error=str(e))
            if attempt < 2:
                await asyncio.sleep(3)
            continue

    # Every attempt failed to yield scorable JSON. This is a QA outage, not a
    # bad story: mark the report unavailable and keep the prior score so
    # downstream gates skip the adversarial check instead of reading a parser
    # failure as score 0.0.
    logger.error("adversarial_editor.unavailable", attempts=3)
    return {
        "adversarial_report": {
            "adversarial_unavailable": True,
            "raw": report.get("content") if isinstance(report, dict) else None,
        },
        "adversarial_score": prior_score,
    }


async def continuity_qa(state: StoryState) -> dict[str, Any]:
    """Run continuity and bible-compliance QA agent."""
    settings = get_settings()
    gemini = GeminiClient(settings)

    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    time_period = getattr(empire, "time_period", "") if empire else ""
    title = state.get("title", "")
    summary = state.get("summary", "")
    story_bible = state.get("story_bible", {})
    story_bible_json = json.dumps(story_bible, ensure_ascii=False, indent=2)

    # Build full text from pages
    pages = state.get("pages", [])
    full_text_parts: list[str] = []
    total_words = 0
    for page in pages:
        if total_words >= 25000:
            break
        full_text_parts.append(f"--- PAGE {page.number} ---\n{page.content}")
        total_words += len(page.content.split())
    full_text = "\n\n".join(full_text_parts)

    user_prompt = QA_CONTINUITY_USER.format(
        empire_name=empire_name,
        time_period=time_period,
        title=title,
        story_bible=story_bible_json,
        summary=summary,
        full_text=full_text,
    )

    messages = [
        {"role": "system", "content": QA_CONTINUITY_SYSTEM},
        {"role": "user", "content": user_prompt},
    ]

    report: dict[str, Any] = {}
    score = 0.0

    for attempt in range(3):
        try:
            content = await _generate_text_model(
                settings=settings,
                model=settings.qa_model,
                system_prompt=QA_CONTINUITY_SYSTEM,
                user_prompt=user_prompt,
                temperature=_qa_model_temperature(settings),
                max_tokens=settings.gemini_qa_max_tokens,
                response_mime_type="application/json",
                thinking_budget=settings.gemini_qa_thinking_budget,
                think=settings.qa_think,
            )
            if content:
                report = _parse_json(content)
                score = float(report.get("overall_score", 0.0))
                logger.info(
                    "continuity_qa.done",
                    score=score,
                    passed=report.get("passed", False),
                    attempt=attempt + 1,
                )
                break
        except Exception as e:
            logger.warning(
                "continuity_qa.retry",
                attempt=attempt + 1,
                error=str(e),
            )
            if attempt < 2:
                await asyncio.sleep(2)

    return {
        "continuity_report": report,
        "continuity_score": score,
    }


async def run_all_qa(state: StoryState) -> dict[str, Any]:
    """Run all 4 QA agents in parallel and return merged results."""
    logger.info("run_all_qa.start")

    results = await asyncio.gather(
        historical_qa(state),
        tone_qa(state),
        coherence_qa(state),
        continuity_qa(state),
        literary_qa(state),
        adversarial_editor_qa(state),
        return_exceptions=True,
    )

    merged: dict[str, Any] = {}
    for label, result in zip(
        ("historical", "tone", "coherence", "continuity", "literary", "adversarial"),
        results,
        strict=True,
    ):
        if isinstance(result, Exception):
            logger.error("run_all_qa.agent_failed", agent=label, error=str(result))
            # Inject a safe fallback so the pipeline doesn't crash
            if label == "adversarial":
                # Advisory-only agent: an empty report just means no extra edits
                merged["adversarial_report"] = {}
                merged["adversarial_score"] = 0.0
            elif label == "historical":
                merged["historical_report"] = {"overall_score": 0.5, "passed": False}
                merged["historical_score"] = 0.5
            elif label == "tone":
                merged["tone_report"] = {"overall_score": 0.5, "passed": False}
                merged["tone_score"] = 0.5
            elif label == "coherence":
                merged["coherence_report"] = {"overall_score": 0.5, "passed": False}
                merged["coherence_score"] = 0.5
            elif label == "continuity":
                merged["continuity_report"] = {"overall_score": 0.5, "passed": False}
                merged["continuity_score"] = 0.5
            elif label == "literary":
                merged["literary_report"] = {"overall_score": 0.5, "passed": False}
                merged["literary_score"] = 0.5
        else:
            merged.update(result)

    logger.info("run_all_qa.done")
    return merged


async def qa_aggregator(state: StoryState) -> dict[str, Any]:
    """Aggregate QA scores with weighted formula and determine pass/fail."""
    settings = get_settings()

    historical_score = state.get("historical_score", 0.0)
    tone_score = state.get("tone_score", 0.0)
    coherence_score = state.get("coherence_score", 0.0)
    continuity_score = state.get("continuity_score", 0.0)
    literary_score = state.get("literary_score", 0.0)

    # Weighted score: historical 32%, tone 23%, coherence 15%, continuity 15%, literary 15%
    weighted = (
        historical_score * 0.32
        + tone_score * 0.23
        + coherence_score * 0.15
        + continuity_score * 0.15
        + literary_score * 0.15
    )

    # Pass thresholds — relaxed for historical fiction (invented characters always score lower)
    passes = (
        historical_score >= 0.70
        and tone_score >= 0.85
        and coherence_score >= 0.72  # Kimi baseline for our stories is ~0.74
        and continuity_score >= 0.72
        and literary_score >= 0.78
        and weighted >= 0.78
    )

    # Build QaReport list
    qa_reports: list[dict[str, Any]] = []
    report_map = [
        ("Historical QA", settings.qa_model, historical_score, state.get("historical_report", {})),
        ("Tone QA", settings.qa_model, tone_score, state.get("tone_report", {})),
        ("Coherence QA", settings.qa_model, coherence_score, state.get("coherence_report", {})),
        ("Continuity QA", settings.qa_model, continuity_score, state.get("continuity_report", {})),
        ("Literary QA", settings.qa_model, literary_score, state.get("literary_report", {})),
        # Advisory only: recorded for visibility, excluded from weighted score
        # and the pass gate above.
        (
            "Adversarial Editor",
            settings.qa_model,
            state.get("adversarial_score", 0.0),
            state.get("adversarial_report", {}),
        ),
    ]
    for agent_name, model, score, report in report_map:
        if isinstance(report, dict):
            passed = report.get("passed", score >= 0.80)
            qa_reports.append({
                "agent_name": agent_name,
                "model": model,
                "score": score,
                "passed": passed,
                "feedback": json.dumps(report, ensure_ascii=False),
                "suggested_revisions": report.get("revision_suggestions", [])
                if isinstance(report.get("revision_suggestions"), list)
                else [],
                "timestamp": datetime.now(UTC).isoformat(),
            })

    logger.info(
        "qa_aggregator.done",
        historical=historical_score,
        tone=tone_score,
        coherence=coherence_score,
        continuity=continuity_score,
        literary=literary_score,
        weighted=round(weighted, 3),
        passed=passes,
    )

    return {
        "qa_reports": qa_reports,
        "qa_score": round(weighted, 4),
        "qa_passed": passes,
    }


def _adversarial_repair_trigger_issues(state: StoryState) -> list[str]:
    """Return concrete hostile-editor notes worth one surgical GLM repair."""
    if state.get("adversarial_repair_done", False):
        return []

    report = state.get("adversarial_report", {}) or {}
    if not isinstance(report, dict):
        return []

    issues: list[str] = []
    for key in ("revision_suggestions", "issues_found"):
        values = report.get(key, [])
        if not isinstance(values, list):
            continue
        for value in values:
            text = _feedback_to_text(value)
            if text:
                issues.append(text)

    worst_habit = _feedback_to_text(report.get("worst_habit", ""))
    if worst_habit:
        issues.append(f"Worst habit: {worst_habit}")

    return list(dict.fromkeys(issues))[:10]


def _story_doctor_trigger_issues(state: StoryState) -> list[str]:
    """Return issues serious enough to justify a full-story doctor pass.

    The story doctor is intentionally expensive: it rewrites every page as
    JSON. Use it for real quality risk, not for small advisory notes on an
    otherwise publish-grade story.
    """
    issues: list[str] = []
    qa_score = float(state.get("qa_score", 0.0) or 0.0)
    literary_score = float(state.get("literary_score", 0.0) or 0.0)
    coherence_score = float(state.get("coherence_score", 0.0) or 0.0)
    continuity_score = float(state.get("continuity_score", 0.0) or 0.0)

    if qa_score and qa_score < 0.90:
        issues.append(f"weighted QA is borderline ({qa_score:.2f})")
    if literary_score and literary_score < 0.90:
        issues.append(f"literary score is low ({literary_score:.2f})")
    if coherence_score and coherence_score < 0.88:
        issues.append(f"coherence score is low ({coherence_score:.2f})")
    if continuity_score and continuity_score < 0.88:
        issues.append(f"continuity score is low ({continuity_score:.2f})")

    content_report = state.get("content_report", {}) or {}
    if isinstance(content_report, dict):
        hard_quality = [
            issue
            for issue in content_report.get("quality_issues", []) or []
            if isinstance(issue, str)
            and (
                "youth-authority" in issue.lower()
                or issue.startswith("AI prose hard:")
                or "hard" in issue.lower()
            )
        ]
        issues.extend(hard_quality[:4])

    return list(dict.fromkeys(issues))[:8]


def revision_router(
    state: StoryState,
) -> Literal["story_doctor", "adversarial_repair", "generate_image_prompts", "revise_story", "save_failed"]:
    """Route after QA aggregation based on pass/fail and revision count."""
    if state.get("qa_passed"):
        settings = get_settings()
        if (
            settings.adversarial_repair_enabled
            and state.get("adversarial_score", 1.0) < settings.adversarial_repair_threshold
            and _adversarial_repair_trigger_issues(state)
        ):
            return "adversarial_repair"
        if (
            settings.story_doctor_enabled
            and not state.get("story_doctor_done", False)
            and _story_doctor_trigger_issues(state)
        ):
            return "story_doctor"
        return "generate_image_prompts"

    revision_count = state.get("revision_count", 0)
    max_revisions = state.get("max_revisions", 3)

    if revision_count >= max_revisions:
        logger.warning(
            "revision_router.max_revisions",
            revision_count=revision_count,
            max_revisions=max_revisions,
        )
        return "save_failed"

    return "revise_story"


def _pages_for_editor(pages: list[Page]) -> str:
    """Serialize pages compactly for the story-doctor prompt."""
    return json.dumps(
        [
            {
                "page_number": page.number,
                "content": page.content,
                "word_count": page.word_count or len(page.content.split()),
            }
            for page in pages
        ],
        ensure_ascii=False,
        indent=2,
    )


def _guard_editor_page_lengths(
    state: StoryState,
    pages: list[Page],
    revised_by_number: dict[int, str],
    node: str,
) -> dict[int, str]:
    """Polish passes must never push a valid page outside the hard word bounds
    the content validator enforces; keep the original prose when a rewrite does.
    """
    min_words = state["page_min_words"]
    hard_max = _hard_page_max_words(state["page_max_words"])
    guarded = dict(revised_by_number)
    for page in pages:
        revised = guarded.get(page.number)
        if revised is None:
            continue
        revised_words = len(revised.split())
        if min_words <= revised_words <= hard_max:
            continue
        original_words = page.word_count or len(page.content.split())
        if min_words <= original_words <= hard_max:
            guarded[page.number] = page.content
            logger.warning(
                f"{node}.length_guard_reverted",
                page=page.number,
                revised_words=revised_words,
                original_words=original_words,
            )
    return guarded


def _post_edit_validation_reset() -> dict[str, Any]:
    """Clear stale validation/QA summaries after an editor changes page text."""
    return {
        "content_valid": False,
        "content_report": {},
        "quality_issues": [],
        "qa_score": 0.0,
        "qa_passed": False,
    }


def _qa_feedback_summary(state: StoryState) -> str:
    """Return compact QA feedback for final story doctor."""
    parts: list[str] = []
    content_report = state.get("content_report", {})
    if isinstance(content_report, dict):
        for issue in content_report.get("advisory_issues", [])[:8]:
            parts.append(f"[Content advisory] {_feedback_to_text(issue)}")
    for key in (
        "historical_report",
        "tone_report",
        "coherence_report",
        "continuity_report",
        "literary_report",
        "adversarial_report",
    ):
        report = state.get(key, {}) or {}
        if not isinstance(report, dict):
            continue
        label = key.replace("_report", "").title()
        suggestions = report.get("revision_suggestions", [])
        if isinstance(suggestions, list):
            for suggestion in suggestions[:5]:
                parts.append(f"[{label}] {_feedback_to_text(suggestion)}")
        issues = report.get("issues_found", [])
        if isinstance(issues, list):
            for issue in issues[:5]:
                parts.append(f"[{label}] {_feedback_to_text(issue)}")
    return _compact_text("\n".join(parts) if parts else "(none)", 4000)


def _line_edit_trigger_issues(state: StoryState) -> list[str]:
    """Return advisory issues that should trigger the surgical line edit."""
    settings = get_settings()
    quality_issues = list(state.get("quality_issues") or [])
    content_report = state.get("content_report", {}) or {}
    if isinstance(content_report, dict):
        quality_issues.extend(
            issue
            for issue in content_report.get("quality_issues", []) or []
            if isinstance(issue, str)
        )

    deduped: list[str] = []
    seen: set[str] = set()
    for issue in quality_issues:
        if not isinstance(issue, str):
            continue
        if issue in seen:
            continue
        seen.add(issue)
        deduped.append(issue)

    repeated = [
        issue for issue in deduped if issue.startswith("Repeated phrase appears")
    ]
    modern_voice = [
        issue for issue in deduped if issue.startswith("Modern voice phrase:")
    ]
    stock_idioms = [
        issue for issue in deduped if issue.startswith("Stock idiom repeated")
    ]
    tag_tics = [
        issue for issue in deduped if issue.startswith("Dialogue tag tic repeated")
    ]
    awkward_diction = [
        issue for issue in deduped if issue.startswith("Awkward generated diction:")
    ]
    explanation_density = [
        issue for issue in deduped if issue.startswith("Explanation density:")
    ]
    teen_clarity = [
        issue for issue in deduped if issue.startswith("Teen clarity:")
    ]
    trigger: list[str] = []
    if len(repeated) >= settings.story_line_edit_repeat_issue_min:
        trigger.extend(repeated)
    if modern_voice:
        trigger.extend(modern_voice)
    if stock_idioms:
        trigger.extend(stock_idioms)
    if tag_tics:
        trigger.extend(tag_tics)
    if awkward_diction:
        trigger.extend(awkward_diction)
    if explanation_density:
        trigger.extend(explanation_density)
    if teen_clarity:
        trigger.extend(teen_clarity)
    return trigger[:10]


def _ai_prose_trigger_issues(state: StoryState) -> list[str]:
    """Return hard AI-prose issues that should trigger one humanizing pass."""
    if state.get("ai_prose_pass_done", False):
        return []

    content_report = state.get("content_report", {}) or {}
    issues: list[str] = []
    if isinstance(content_report, dict):
        ai_report = content_report.get("ai_prose_report", {})
        if isinstance(ai_report, dict):
            issues.extend(
                f"AI prose hard: {issue}"
                for issue in ai_report.get("hard", []) or []
                if isinstance(issue, str)
            )
    issues.extend(
        issue
        for issue in state.get("quality_issues", []) or []
        if isinstance(issue, str) and issue.startswith("AI prose hard:")
    )
    return list(dict.fromkeys(issues))[:12]


def content_quality_router(
    state: StoryState,
) -> Literal["line_edit_story", "ai_prose_pass", "run_all_qa", "save_failed"]:
    """Route after content validation, with optional advisory line-edit pass."""
    if state.get("generation_status") == "failed" or state.get("error"):
        return "save_failed"
    if not state.get("content_valid", False):
        return "save_failed"

    settings = get_settings()
    story_doctor_ready = (
        state.get("story_doctor_done", False)
        or not settings.story_doctor_enabled
    )
    if not story_doctor_ready:
        return "run_all_qa"

    if (
        settings.story_line_edit_enabled
        and not state.get("line_edit_done", False)
        and _line_edit_trigger_issues(state)
    ):
        return "line_edit_story"
    if (
        settings.ai_prose_pass_enabled
        and settings.ai_prose_pass_hard_retry_limit > 0
        and _ai_prose_trigger_issues(state)
    ):
        return "ai_prose_pass"
    return "run_all_qa"


async def story_doctor(state: StoryState) -> dict[str, Any]:
    """Final surgical rewrite for literary quality before image generation."""
    if state.get("story_doctor_done"):
        return {"story_doctor_done": True}

    pages = state.get("pages", [])
    if not pages:
        return {"story_doctor_done": True, "story_doctor_report": {"skipped": "no pages"}}

    settings = get_settings()
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    time_period = getattr(empire, "time_period", "") if empire else ""
    story_bible = state.get("story_bible", {})

    try:
        raw = await _generate_story_writer_json(
            settings=settings,
            model=settings.story_doctor_model,
            system_prompt=STORY_DOCTOR_SYSTEM,
            user_prompt=STORY_DOCTOR_USER.format(
                empire_name=empire_name,
                time_period=time_period,
                target_age=state.get("target_age", 14),
                story_bible=json.dumps(story_bible, ensure_ascii=False, indent=2),
                qa_feedback=_qa_feedback_summary(state),
                title=state.get("title", ""),
                subtitle=state.get("subtitle", ""),
                summary=state.get("summary", ""),
                pages_json=_pages_for_editor(pages),
            ),
            temperature=settings.story_doctor_temperature,
            max_tokens=settings.story_doctor_max_tokens,
            thinking_budget=settings.story_doctor_thinking_budget,
            think=settings.story_doctor_think,
        )
        payload = _parse_json(raw)
        if payload.get("_parse_fallback"):
            logger.warning("story_doctor.parse_failed")
            return {
                "story_doctor_done": True,
                "story_doctor_report": {"skipped": "parse_failed"},
            }

        revised_pages_raw = payload.get("pages", [])
        if not isinstance(revised_pages_raw, list) or len(revised_pages_raw) != len(pages):
            logger.warning(
                "story_doctor.page_count_mismatch",
                expected=len(pages),
                got=len(revised_pages_raw) if isinstance(revised_pages_raw, list) else "invalid",
            )
            return {
                "story_doctor_done": True,
                "story_doctor_report": {"skipped": "page_count_mismatch"},
            }

        revised_pages_by_number: dict[int, str] = {}
        for item in revised_pages_raw:
            if not isinstance(item, dict):
                continue
            try:
                pn = int(item.get("page_number") or item.get("number"))
            except (TypeError, ValueError):
                continue
            content = str(item.get("content", "") or "").strip()
            if content:
                revised_pages_by_number[pn] = _clean_page_content(content, empire=empire)

        if len(revised_pages_by_number) != len(pages):
            logger.warning("story_doctor.incomplete_pages", got=len(revised_pages_by_number))
            return {
                "story_doctor_done": True,
                "story_doctor_report": {"skipped": "incomplete_pages"},
            }

        revised_pages_by_number = _guard_editor_page_lengths(
            state, pages, revised_pages_by_number, "story_doctor"
        )

        updated_pages: list[Page] = []
        for page in pages:
            content = revised_pages_by_number[page.number]
            updated_pages.append(
                Page(
                    number=page.number,
                    content=content,
                    word_count=len(content.split()),
                    image_url=page.image_url,
                    image_placement=page.image_placement,
                    image_prompt=page.image_prompt,
                    image_alt_text=page.image_alt_text,
                    image_description=page.image_description,
                )
            )

        report = payload.get("editorial_report", {})
        if not isinstance(report, dict):
            report = {"note": str(report)}
        report["rewritten_pages"] = len(updated_pages)
        logger.info("story_doctor.done", pages=len(updated_pages))
        return {
            "title": payload.get("title") or state.get("title", ""),
            "subtitle": payload.get("subtitle") or state.get("subtitle", ""),
            "summary": payload.get("summary") or state.get("summary", ""),
            "pages": updated_pages,
            "story_doctor_done": True,
            "story_doctor_report": report,
            "generation_status": "revision",
            "error": None,
            **_post_edit_validation_reset(),
        }
    except Exception as e:
        logger.warning("story_doctor.failed", error=str(e))
        return {
            "story_doctor_done": True,
            "story_doctor_report": {"skipped": "exception", "error": str(e)},
        }


async def adversarial_repair(state: StoryState) -> dict[str, Any]:
    """Use GLM to fix concrete hostile-editor craft notes after accepted QA."""
    if state.get("adversarial_repair_done"):
        return {"adversarial_repair_done": True}

    trigger_issues = _adversarial_repair_trigger_issues(state)
    if not trigger_issues:
        return {
            "adversarial_repair_done": True,
            "adversarial_repair_report": {"skipped": "no_trigger"},
        }

    pages = state.get("pages", [])
    if not pages:
        return {
            "adversarial_repair_done": True,
            "adversarial_repair_report": {"skipped": "no_pages"},
        }

    settings = get_settings()
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    time_period = getattr(empire, "time_period", "") if empire else ""
    story_bible = state.get("story_bible", {})

    try:
        raw = await _generate_story_writer_json(
            settings=settings,
            model=settings.adversarial_repair_model,
            system_prompt=ADVERSARIAL_REPAIR_SYSTEM,
            user_prompt=ADVERSARIAL_REPAIR_USER.format(
                empire_name=empire_name,
                time_period=time_period,
                target_age=state.get("target_age", 14),
                story_bible=json.dumps(story_bible, ensure_ascii=False, indent=2),
                adversarial_score=state.get("adversarial_score", 0.0),
                adversarial_issues="\n".join(
                    f"- {issue}" for issue in trigger_issues
                ),
                title=state.get("title", ""),
                subtitle=state.get("subtitle", ""),
                summary=state.get("summary", ""),
                pages_json=_pages_for_editor(pages),
            ),
            temperature=settings.adversarial_repair_temperature,
            max_tokens=settings.adversarial_repair_max_tokens,
            thinking_budget=settings.adversarial_repair_thinking_budget,
            think=settings.adversarial_repair_think,
        )
        payload = _parse_json(raw)
        if payload.get("_parse_fallback"):
            logger.warning("adversarial_repair.parse_failed")
            return {
                "adversarial_repair_done": True,
                "adversarial_repair_report": {
                    "skipped": "parse_failed",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_raw = payload.get("pages", [])
        if not isinstance(revised_pages_raw, list) or len(revised_pages_raw) != len(pages):
            logger.warning(
                "adversarial_repair.page_count_mismatch",
                expected=len(pages),
                got=len(revised_pages_raw) if isinstance(revised_pages_raw, list) else "invalid",
            )
            return {
                "adversarial_repair_done": True,
                "adversarial_repair_report": {
                    "skipped": "page_count_mismatch",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_by_number: dict[int, str] = {}
        for item in revised_pages_raw:
            if not isinstance(item, dict):
                continue
            try:
                pn = int(item.get("page_number") or item.get("number"))
            except (TypeError, ValueError):
                continue
            content = str(item.get("content", "") or "").strip()
            if content:
                revised_pages_by_number[pn] = _clean_page_content(content, empire=empire)

        if len(revised_pages_by_number) != len(pages):
            logger.warning("adversarial_repair.incomplete_pages", got=len(revised_pages_by_number))
            return {
                "adversarial_repair_done": True,
                "adversarial_repair_report": {
                    "skipped": "incomplete_pages",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_by_number = _guard_editor_page_lengths(
            state, pages, revised_pages_by_number, "adversarial_repair"
        )

        updated_pages: list[Page] = []
        for page in pages:
            content = revised_pages_by_number[page.number]
            updated_pages.append(
                Page(
                    number=page.number,
                    content=content,
                    word_count=len(content.split()),
                    image_url=page.image_url,
                    image_placement=page.image_placement,
                    image_prompt=page.image_prompt,
                    image_alt_text=page.image_alt_text,
                    image_description=page.image_description,
                )
            )

        report = payload.get("editorial_report", {})
        if not isinstance(report, dict):
            report = {"note": str(report)}
        report["trigger_issues"] = trigger_issues
        report["repaired_pages"] = len(updated_pages)
        logger.info(
            "adversarial_repair.done",
            pages=len(updated_pages),
            trigger_issues=len(trigger_issues),
            adversarial_score=state.get("adversarial_score", 0.0),
        )
        return {
            "pages": updated_pages,
            "adversarial_repair_done": True,
            "adversarial_repair_report": report,
            "generation_status": "revision",
            "error": None,
            **_post_edit_validation_reset(),
        }
    except Exception as e:
        logger.warning("adversarial_repair.failed", error=str(e))
        return {
            "adversarial_repair_done": True,
            "adversarial_repair_report": {
                "skipped": "exception",
                "error": str(e),
                "trigger_issues": trigger_issues,
            },
        }


async def line_edit_story(state: StoryState) -> dict[str, Any]:
    """Surgical line edit for repeated phrasing and modern voice drift."""
    if state.get("line_edit_done"):
        return {"line_edit_done": True}

    trigger_issues = _line_edit_trigger_issues(state)
    if not trigger_issues:
        return {"line_edit_done": True, "line_edit_report": {"skipped": "no_trigger"}}

    pages = state.get("pages", [])
    if not pages:
        return {"line_edit_done": True, "line_edit_report": {"skipped": "no_pages"}}

    settings = get_settings()
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    time_period = getattr(empire, "time_period", "") if empire else ""
    story_bible = state.get("story_bible", {})

    try:
        raw = await _generate_story_writer_json(
            settings=settings,
            model=settings.line_edit_model,
            system_prompt=LINE_EDIT_SYSTEM,
            user_prompt=LINE_EDIT_USER.format(
                empire_name=empire_name,
                time_period=time_period,
                target_age=state.get("target_age", 14),
                story_bible=json.dumps(story_bible, ensure_ascii=False, indent=2),
                quality_issues="\n".join(f"- {issue}" for issue in trigger_issues),
                title=state.get("title", ""),
                subtitle=state.get("subtitle", ""),
                summary=state.get("summary", ""),
                pages_json=_pages_for_editor(pages),
            ),
            temperature=settings.line_edit_temperature,
            max_tokens=settings.line_edit_max_tokens,
            thinking_budget=settings.line_edit_thinking_budget,
            think=settings.line_edit_think,
        )
        payload = _parse_json(raw)
        if payload.get("_parse_fallback"):
            logger.warning("line_edit_story.parse_failed")
            return {
                "line_edit_done": True,
                "line_edit_report": {"skipped": "parse_failed", "trigger_issues": trigger_issues},
            }

        revised_pages_raw = payload.get("pages", [])
        if not isinstance(revised_pages_raw, list) or len(revised_pages_raw) != len(pages):
            logger.warning(
                "line_edit_story.page_count_mismatch",
                expected=len(pages),
                got=len(revised_pages_raw) if isinstance(revised_pages_raw, list) else "invalid",
            )
            return {
                "line_edit_done": True,
                "line_edit_report": {
                    "skipped": "page_count_mismatch",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_by_number: dict[int, str] = {}
        for item in revised_pages_raw:
            if not isinstance(item, dict):
                continue
            try:
                pn = int(item.get("page_number") or item.get("number"))
            except (TypeError, ValueError):
                continue
            content = str(item.get("content", "") or "").strip()
            if content:
                revised_pages_by_number[pn] = _clean_page_content(content, empire=empire)

        if len(revised_pages_by_number) != len(pages):
            logger.warning("line_edit_story.incomplete_pages", got=len(revised_pages_by_number))
            return {
                "line_edit_done": True,
                "line_edit_report": {
                    "skipped": "incomplete_pages",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_by_number = _guard_editor_page_lengths(
            state, pages, revised_pages_by_number, "line_edit_story"
        )

        updated_pages: list[Page] = []
        for page in pages:
            content = revised_pages_by_number[page.number]
            updated_pages.append(
                Page(
                    number=page.number,
                    content=content,
                    word_count=len(content.split()),
                    image_url=page.image_url,
                    image_placement=page.image_placement,
                    image_prompt=page.image_prompt,
                    image_alt_text=page.image_alt_text,
                    image_description=page.image_description,
                )
            )

        report = payload.get("editorial_report", {})
        if not isinstance(report, dict):
            report = {"note": str(report)}
        report["trigger_issues"] = trigger_issues
        report["line_edited_pages"] = len(updated_pages)
        logger.info(
            "line_edit_story.done",
            pages=len(updated_pages),
            trigger_issues=len(trigger_issues),
        )
        return {
            "pages": updated_pages,
            "line_edit_done": True,
            "line_edit_report": report,
            "generation_status": "revision",
            "error": None,
            **_post_edit_validation_reset(),
        }
    except Exception as e:
        logger.warning("line_edit_story.failed", error=str(e))
        return {
            "line_edit_done": True,
            "line_edit_report": {
                "skipped": "exception",
                "error": str(e),
                "trigger_issues": trigger_issues,
            },
        }


async def ai_prose_pass(state: StoryState) -> dict[str, Any]:
    """Humanize AI-like prose tells without changing story structure."""
    if state.get("ai_prose_pass_done"):
        return {"ai_prose_pass_done": True}

    trigger_issues = _ai_prose_trigger_issues(state)
    if not trigger_issues:
        return {
            "ai_prose_pass_done": True,
            "ai_prose_pass_report": {"skipped": "no_trigger"},
        }

    pages = state.get("pages", [])
    if not pages:
        return {
            "ai_prose_pass_done": True,
            "ai_prose_pass_report": {"skipped": "no_pages"},
        }

    settings = get_settings()
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    time_period = getattr(empire, "time_period", "") if empire else ""
    story_bible = state.get("story_bible", {})

    try:
        raw = await _generate_story_writer_json(
            settings=settings,
            model=settings.ai_prose_pass_model,
            system_prompt=AI_PROSE_PASS_SYSTEM,
            user_prompt=AI_PROSE_PASS_USER.format(
                empire_name=empire_name,
                time_period=time_period,
                target_age=state.get("target_age", 14),
                story_bible=json.dumps(story_bible, ensure_ascii=False, indent=2),
                quality_issues="\n".join(f"- {issue}" for issue in trigger_issues),
                title=state.get("title", ""),
                subtitle=state.get("subtitle", ""),
                summary=state.get("summary", ""),
                pages_json=_pages_for_editor(pages),
            ),
            temperature=settings.ai_prose_pass_temperature,
            max_tokens=settings.ai_prose_pass_max_tokens,
            thinking_budget=settings.ai_prose_pass_thinking_budget,
            think=settings.ai_prose_pass_think,
        )
        payload = _parse_json(raw)
        if payload.get("_parse_fallback"):
            logger.warning("ai_prose_pass.parse_failed")
            return {
                "ai_prose_pass_done": True,
                "ai_prose_pass_report": {
                    "skipped": "parse_failed",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_raw = payload.get("pages", [])
        if not isinstance(revised_pages_raw, list) or len(revised_pages_raw) != len(pages):
            logger.warning(
                "ai_prose_pass.page_count_mismatch",
                expected=len(pages),
                got=len(revised_pages_raw) if isinstance(revised_pages_raw, list) else "invalid",
            )
            return {
                "ai_prose_pass_done": True,
                "ai_prose_pass_report": {
                    "skipped": "page_count_mismatch",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_by_number: dict[int, str] = {}
        for item in revised_pages_raw:
            if not isinstance(item, dict):
                continue
            try:
                pn = int(item.get("page_number") or item.get("number"))
            except (TypeError, ValueError):
                continue
            content = str(item.get("content", "") or "").strip()
            if content:
                revised_pages_by_number[pn] = _clean_page_content(content, empire=empire)

        if len(revised_pages_by_number) != len(pages):
            logger.warning("ai_prose_pass.incomplete_pages", got=len(revised_pages_by_number))
            return {
                "ai_prose_pass_done": True,
                "ai_prose_pass_report": {
                    "skipped": "incomplete_pages",
                    "trigger_issues": trigger_issues,
                },
            }

        revised_pages_by_number = _guard_editor_page_lengths(
            state, pages, revised_pages_by_number, "ai_prose_pass"
        )

        updated_pages: list[Page] = []
        for page in pages:
            content = revised_pages_by_number[page.number]
            updated_pages.append(
                Page(
                    number=page.number,
                    content=content,
                    word_count=len(content.split()),
                    image_url=page.image_url,
                    image_placement=page.image_placement,
                    image_prompt=page.image_prompt,
                    image_alt_text=page.image_alt_text,
                    image_description=page.image_description,
                )
            )

        report = payload.get("editorial_report", {})
        if not isinstance(report, dict):
            report = {"note": str(report)}
        report["trigger_issues"] = trigger_issues
        report["humanized_pages"] = len(updated_pages)
        logger.info(
            "ai_prose_pass.done",
            pages=len(updated_pages),
            trigger_issues=len(trigger_issues),
        )
        return {
            "pages": updated_pages,
            "ai_prose_pass_done": True,
            "ai_prose_pass_report": report,
            "generation_status": "revision",
            "error": None,
            **_post_edit_validation_reset(),
        }
    except Exception as e:
        logger.warning("ai_prose_pass.failed", error=str(e))
        return {
            "ai_prose_pass_done": True,
            "ai_prose_pass_report": {
                "skipped": "exception",
                "error": str(e),
                "trigger_issues": trigger_issues,
            },
        }


async def revise_story(state: StoryState) -> dict[str, Any]:
    """Targeted page-by-page revision based on QA feedback."""
    settings = get_settings()
    llm = StoryLLMClient(settings)
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    title = state.get("title", "")
    story_bible = state.get("story_bible", {})
    story_bible_json = json.dumps(story_bible, ensure_ascii=False, indent=2)

    pages = state.get("pages", [])
    revision_count = state.get("revision_count", 0) + 1
    page_issues = _extract_page_level_issues(state)

    logger.info(
        "revise_story.start",
        revision=revision_count,
        pages_with_issues=len(page_issues),
    )

    if not page_issues:
        logger.info("revise_story.no_issues — skipping revision")
        return {"pages": pages, "revision_count": revision_count}

    updated_pages: list[Page] = list(pages)

    for page_index, issues in page_issues.items():
        idx = page_index - 1
        if idx < 0 or idx >= len(pages):
            continue

        original_page = pages[idx]
        issue_text = "\n".join(f"- {issue}" for issue in issues)

        # Surrounding page context
        prev_content = pages[idx - 1].content if idx > 0 else "(none)"
        next_content = pages[idx + 1].content if idx + 1 < len(pages) else "(none)"

        revision_prompt = (
            f"Revise page {page_index} of \"{title}\" ({empire_name}).\n\n"
            f"STORY BIBLE:\n{story_bible_json}\n\n"
            f"PREVIOUS PAGE (page {idx}):\n{prev_content[-300:] if idx > 0 else prev_content}\n\n"
            f"NEXT PAGE (page {idx + 2}):\n{next_content[:300] if idx + 1 < len(pages) else next_content}\n\n"
            f"ORIGINAL PAGE {page_index} CONTENT:\n{original_page.content}\n\n"
            f"ISSUES TO FIX:\n{issue_text}\n\n"
            f"Rewrite just this page. Keep it consistent with surrounding pages. "
            f"Do not change names, relationships, or established facts. "
            f"Maintain the same length (~{original_page.word_count} words). "
            f"Write prose only, no JSON or markdown."
        )

        try:
            response = await llm.write_page(
                system_prompt=STORY_PAGE_SYSTEM,
                user_prompt=revision_prompt,
                think=settings.page_writer_think,
            )
            new_content = _extract_page_text(str(response.get("content", "") or ""))
            if new_content:
                new_content = _clean_page_content(new_content, empire=empire)
                updated_pages[idx] = Page(
                    number=page_index,
                    content=new_content,
                    word_count=len(new_content.split()),
                    image_url=original_page.image_url,
                    image_placement=original_page.image_placement,
                    image_prompt=original_page.image_prompt,
                    image_alt_text=original_page.image_alt_text,
                    image_description=original_page.image_description,
                )
                logger.info("revise_story.page_updated", page=page_index)
            else:
                logger.warning("revise_story.empty_response", page=page_index)
        except Exception as e:
            logger.error("revise_story.page_error", page=page_index, error=str(e))

    logger.info("revise_story.done", updated_pages=len(updated_pages))

    return {
        "pages": updated_pages,
        "revision_count": revision_count,
        "generation_status": "revision",
        "error": None,
    }


def _extract_middle_excerpt(content: str, start_words: int = 30, length_words: int = 90) -> str:
    """Extract a middle excerpt that captures the actual scene, not just the opening."""
    words = content.split()
    if len(words) <= start_words + 20:
        # Short page — just use first chunk
        return " ".join(words[:100])
    start = min(start_words, max(0, len(words) - length_words - 10))
    end = min(start + length_words, len(words))
    return " ".join(words[start:end])


def _extract_visual_payoff_excerpt(content: str, length_words: int = 100) -> str:
    """Pick a constructive visual payoff moment from the page, if one exists.

    Image models tend to over-render confrontation when the page contains both
    conflict and proof. This heuristic is empire-agnostic: it looks for visible
    action with tools, objects, repairs, demonstrations, rescues, reveals, or
    recognition, and downranks pure accusation/violence.
    """
    chunks = [chunk.strip() for chunk in re.split(r"\n\s*\n", content or "") if chunk.strip()]
    if not chunks:
        sentences = re.split(r"(?<=[.!?])\s+", content or "")
        chunks = [" ".join(sentences[i : i + 3]).strip() for i in range(0, len(sentences), 3)]

    positive_terms = (
        "show", "shows", "showed", "demonstrat", "prove", "proves", "proved",
        "placed", "place", "sets", "set", "held", "holds", "lifted", "floated",
        "float", "mended", "repaired", "finished", "opened", "revealed", "saved",
        "guided", "accepted", "awarded", "recognized", "recognition", "honor",
        "tool", "instrument", "craft", "work", "rescue", "safe", "home",
    )
    concrete_terms = (
        "bowl", "bucket", "lamp", "leaf", "palm", "iron", "stone", "wood",
        "rope", "ship", "boat", "horse", "elephant", "cart", "wheel", "statue",
        "bronze", "copper", "clay", "needle", "water", "grain", "thread",
        "cloth", "map", "chisel", "hammer", "oar", "seed", "wall", "gate",
    )
    conflict_terms = (
        "accus", "angry", "fury", "furious", "threat", "fight", "battle",
        "blood", "kill", "sword", "blade", "weapon", "banish", "punish",
        "pointed finger", "pointing finger",
    )

    best: tuple[int, int, str] | None = None
    for index, chunk in enumerate(chunks):
        low = chunk.lower()
        score = 0
        score += sum(3 for term in positive_terms if term in low)
        score += sum(1 for term in concrete_terms if term in low)
        score -= sum(3 for term in conflict_terms if term in low)
        # Later-page paragraphs often contain proof/payoff after setup.
        score += min(index, 4)
        if best is None or score > best[0]:
            best = (score, index, chunk)

    if not best or best[0] < 5:
        return ""
    words = best[2].split()
    return " ".join(words[:length_words])


# Common English words that get capitalized at sentence starts — NOT character names
_CHAR_BLOCKLIST = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "for",
    "from", "had", "has", "have", "he", "her", "him", "his", "how", "i",
    "if", "in", "is", "it", "its", "let", "may", "might", "must", "my",
    "no", "not", "of", "on", "one", "or", "our", "out", "she", "should",
    "so", "some", "such", "than", "that", "the", "their", "them", "then",
    "there", "these", "they", "this", "those", "to", "too", "under", "until",
    "up", "us", "was", "we", "were", "what", "when", "where", "which",
    "while", "who", "whom", "whose", "why", "will", "with", "would", "you",
    "your",
    # Scene/place words
    "granite", "mountain", "temple", "kumbam", "vimana", "thanjavur", "monsoon",
    "dawn", "rain", "wind", "stone", "earth", "fire", "water", "sky", "sun",
    "moon", "light", "dark", "shadow", "voice", "sound", "eye", "hand", "foot",
    "head", "face", "heart", "mind", "soul", "master", "page",
}


def _build_character_sheet_from_pages(pages: list[Page]) -> dict[str, str]:
    """Extract recurring characters and build locked physical descriptions from page text."""
    import re
    all_text = "\n\n".join(p.content or "" for p in pages)

    # Step 1: find capitalized words that appear 2+ times and are NOT blocklisted
    words = re.findall(r"\b[A-Z][a-z]+\b", all_text)
    from collections import Counter
    counts = Counter(words)
    candidates = {
        w for w, c in counts.items()
        if c >= 2 and w.lower() not in _CHAR_BLOCKLIST
    }

    # Step 2: include names preceded by character markers (young, old, etc.)
    extra = re.findall(r"(?:young|elderly|old|the|master)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", all_text, re.IGNORECASE)
    for name in extra:
        first = name.split()[0]
        if first.lower() not in _CHAR_BLOCKLIST:
            candidates.add(name)
            candidates.add(first)

    # Step 3: two-word names (e.g., "Kunjara Mallan")
    two_word = re.findall(r"\b([A-Z][a-z]+)\s+([A-Z][a-z]+)\b", all_text)
    for first, second in two_word:
        if (
            first.lower() not in _CHAR_BLOCKLIST
            and second.lower() not in _CHAR_BLOCKLIST
            and counts[first] >= 2
            and counts[second] >= 2
        ):
            candidates.add(f"{first} {second}")

    # Step 4: heuristic — a real character name should appear in dialogue tags or action contexts
    # Look for patterns like: "Name said", "Name looked", "Name sat"
    action_verbs = ("said", "looked", "sat", "stood", "walked", "ran", "held", "wiped", "glanced", "shouted", "leaned", "rested")
    confirmed: set[str] = set()
    for name in candidates:
        for verb in action_verbs:
            pattern = rf"\b{name}\b\s+{verb}\b"
            if re.search(pattern, all_text, re.IGNORECASE):
                confirmed.add(name)
                break

    # Always include Karuppu if present (elephant character)
    if "Karuppu" in all_text:
        confirmed.add("Karuppu")

    # Step 5: build descriptions from text mentions
    sheet: dict[str, str] = {}
    for name in sorted(confirmed):
        # Find sentences containing this name that include physical descriptors
        sentences = re.split(r'(?<=[.!?])\s+', all_text)
        desc_parts: list[str] = []
        for sent in sentences:
            if name not in sent:
                continue
            sent_lower = sent.lower()
            # Only keep sentences with physical/clothing descriptors
            has_descriptor = any(
                kw in sent_lower
                for kw in (
                    "wore", "wearing", "dressed", "veshti", "cotton", "waist", "cloth",
                    "sari", "bare", "sandals", "skin", "hair", "beard", "young",
                    "elderly", "old", "slender", "sturdy", "strong", "grey", "white",
                    "dark", "brown", "black", "notched", "ear", "trunk", "eyes",
                    "hands", "feet", "tall", "short", "thin", "heavy", "muscular",
                    "chain", "ankle", "tusk", "grey"  # for elephant
                )
            )
            if has_descriptor and len(sent) < 350:
                desc_parts.append(sent.strip())
        if desc_parts:
            # De-duplicate and join
            unique = []
            seen = set()
            for d in desc_parts:
                if d not in seen:
                    seen.add(d)
                    unique.append(d)
            sheet[name] = " ".join(unique[:2])[:500]
    return sheet


def _extract_present_characters(page: Page, character_sheet: dict[str, str]) -> dict[str, str]:
    """Return only characters physically present in the scene.

    Uses a heuristic: characters mentioned in the first ~60% of sentences
    are likely physically present; later mentions are often memories,
    dialogue about absent people, or references.
    """
    import re
    present: dict[str, str] = {}
    content = page.content or ""
    sentences = re.split(r"(?<=[.!?])\s+", content)
    if not sentences:
        return present
    # First 60% of sentences = on-screen action; rest = thoughts/dialogue refs
    cutoff = max(3, len(sentences) * 3 // 5)
    on_screen_text = " ".join(sentences[:cutoff])
    for name, desc in character_sheet.items():
        if name in on_screen_text:
            present[name] = desc
    return present


def _character_pronoun_hint(name: str, content: str) -> str:
    """Infer a minimal gender hint from nearby story pronouns for image prompts."""
    if not name or not content:
        return ""
    snippets: list[str] = []
    for match in re.finditer(rf"\b{re.escape(name)}\b", content):
        start = max(0, match.start() - 160)
        end = min(len(content), match.end() + 220)
        snippets.append(content[start:end].lower())
    if not snippets:
        return ""
    nearby = " ".join(snippets)
    female_hits = len(re.findall(r"\b(?:she|her|hers|sister|girl|woman|aunt|mother)\b", nearby))
    male_hits = len(re.findall(r"\b(?:he|him|his|brother|boy|man|uncle|father)\b", nearby))
    if female_hits > male_hits:
        return "Story pronouns indicate she/her; depict as a girl or woman, not a boy or man."
    if male_hits > female_hits:
        return "Story pronouns indicate he/him; depict as a boy or man, not a girl or woman."
    return ""


def _character_descriptions_for_image(
    page: Page,
    character_sheet: dict[str, str] | None,
    key_character_names: list[str] | None = None,
) -> str:
    """Return only characters intended to be physically visible in the image."""
    def image_safe_desc(text: str) -> str:
        cleaned = _sanitize_image_prompt_for_imagen(text)
        if not re.search(r"\b(draped|wrapped|cotton|garment|sari|veshti|dhoti|robe)\b", cleaned, re.I):
            cleaned = (
                f"{cleaned} Wears modest period-appropriate draped or wrapped cotton; "
                "no modern shirt, collar, buttons, pockets, or tailored upper garment."
            )
        return cleaned

    names = [name.strip() for name in (key_character_names or []) if name and name.strip()]
    if character_sheet and names:
        lines: list[str] = []
        for name in names:
            desc = character_sheet.get(name)
            pronoun_hint = _character_pronoun_hint(name, page.content or "")
            if desc:
                safe_desc = image_safe_desc(desc)
                if pronoun_hint and pronoun_hint.lower() not in safe_desc.lower():
                    safe_desc = f"{safe_desc} {pronoun_hint}"
                lines.append(f"- {name}: {safe_desc}")
            else:
                hint = f" {pronoun_hint}" if pronoun_hint else ""
                lines.append(
                    f"- {name}: physically present in this scene; infer a restrained, "
                    "period-appropriate appearance from the page and empire context. "
                    "Use modest draped or wrapped cotton; no modern shirt, collar, "
                    f"buttons, pockets, or tailored upper garment.{hint}"
                )
        return "\n".join(lines)

    if character_sheet:
        present = _extract_present_characters(page, character_sheet)
        if present:
            rows: list[str] = []
            for name, desc in present.items():
                safe_desc = image_safe_desc(desc)
                pronoun_hint = _character_pronoun_hint(name, page.content or "")
                if pronoun_hint and pronoun_hint.lower() not in safe_desc.lower():
                    safe_desc = f"{safe_desc} {pronoun_hint}"
                rows.append(f"- {name}: {safe_desc}")
            return "\n".join(rows)

    alt = getattr(page, "image_alt_text", "") or ""
    return image_safe_desc(alt) if alt else "No named characters in this scene."


def _image_required_anchors(
    *,
    page: Page,
    outline_page: dict[str, Any] | None,
    story_bible: dict[str, Any] | None,
    key_character_names: list[str] | None,
    character_descriptions: str,
) -> str:
    """Build concise visual anchors that prompt generation and visual QA share."""
    bible = story_bible if isinstance(story_bible, dict) else {}
    entities = bible.get("named_entities", {}) if isinstance(bible, dict) else {}
    entities = entities if isinstance(entities, dict) else {}
    central_object = str(entities.get("main_object") or entities.get("central_object") or "").strip()
    protagonist = bible.get("protagonist", {}) if isinstance(bible, dict) else {}
    protagonist = protagonist if isinstance(protagonist, dict) else {}
    protagonist_name = str(protagonist.get("name") or "").strip()
    protagonist_role = str(protagonist.get("role") or "").strip()

    outline = outline_page if isinstance(outline_page, dict) else {}
    scene_description = str(outline.get("scene_description") or page.image_description or "").strip()
    plot_turn = str(outline.get("plot_turn") or "").strip()
    payoff = str(outline.get("payoff_from_previous_hook") or "").strip()
    obstacle = str(outline.get("what_could_go_wrong") or "").strip()
    emotional_tone = str(outline.get("emotional_tone") or "").strip()

    page_text = page.content or ""
    visible_context = " ".join(
        part
        for part in (
            scene_description,
            plot_turn,
            payoff,
            obstacle,
            _extract_middle_excerpt(page_text, start_words=0, length_words=80),
        )
        if part
    )
    lower_visible_context = visible_context.lower()
    props: list[str] = []
    for key, value in entities.items():
        if not isinstance(value, str):
            continue
        value = value.strip()
        if not value or value.lower() in {"none", "null", "n/a", "not applicable"}:
            continue
        if value.lower() in lower_visible_context or key in {"main_object", "central_object"}:
            props.append(value)
    prop_keywords = (
        "yazh", "veena", "drum", "lamp", "palm leaf", "copper plate", "boat",
        "ship", "river", "flood", "loom", "thread", "dye", "granary",
        "pot", "wheel", "elephant", "horse", "cart", "net", "pearl",
        "conch", "basket", "measure", "rope", "oar", "harp",
    )
    for keyword in prop_keywords:
        pattern = rf"\b{re.escape(keyword)}s?\b"
        if re.search(pattern, lower_visible_context) and keyword not in [item.lower() for item in props]:
            props.append(keyword)
    props = props[:8]

    visible_character_names = list(key_character_names or [])
    if (
        protagonist_name
        and re.search(rf"\b{re.escape(protagonist_name)}\b", page_text)
        and protagonist_name not in visible_character_names
    ):
        visible_character_names.insert(0, protagonist_name)
    characters = ", ".join(visible_character_names) or "no named characters"
    lines = [
        f"Characters/roles: {characters}. Preserve role/gender/age band from descriptions: {character_descriptions}",
    ]
    if protagonist_name and re.search(rf"\b{re.escape(protagonist_name)}\b", page_text):
        role_note = f" ({protagonist_role})" if protagonist_role else ""
        lines.append(
            f"Protagonist visibility: {protagonist_name}{role_note} appears in this page text; "
            "include them clearly unless the image is explicitly a close-up of an object."
        )
    if central_object:
        lines.append(f"Central object: {central_object}. It must be visible if the page scene allows it.")
        if re.search(r"\bscrolls?\b", central_object, flags=re.I):
            lines.append(
                "Manuscript material: depict the scroll as South Asian palm-leaf "
                "record strips or a palm-leaf bundle/book with string holes, not "
                "rolled paper scrolls, wooden rollers, or visible readable lettering."
            )
    if scene_description:
        lines.append(f"Setting: {scene_description}")
    action_parts = [part for part in (plot_turn, payoff, obstacle) if part]
    if action_parts:
        lines.append("Core action/payoff: " + " | ".join(action_parts[:3]))
    if emotional_tone:
        lines.append(f"Mood/weather/action tone: {emotional_tone}")
    if props:
        lines.append("Must include/consider props: " + ", ".join(dict.fromkeys(props)))
    return _compact_text("\n".join(lines), 1600)


def _sanitize_image_prompt_for_imagen(prompt: str) -> str:
    """Remove common safety/anachronism triggers from generated image prompts.

    The story can mention age, fear, and body movement. The visual prompt should
    be calmer: exact page scene, modest period clothing, and no body-shape focus.
    """
    text = prompt or ""

    def replace_age(match: re.Match[str]) -> str:
        try:
            age = int(match.group(1))
        except ValueError:
            return "person"
        if age < 18:
            return "young apprentice"
        if age < 30:
            return "young adult"
        return "adult"

    text = re.sub(r"\b(\d{1,2})-year-old\b", replace_age, text)
    text = re.sub(
        r"\b(?:ship|boat|vessel)\s+(?:named\s+|called\s+)?(?:the\s+)?[\"'“”]?[A-Z][A-Za-z-]*(?:-[A-Z][A-Za-z-]*)*[\"'“”]?",
        "large wooden ship",
        text,
    )
    text = re.sub(r"\b(?:ship|boat|vessel)\s+(?:named|called)\s+[^.,;]+", "large wooden ship", text, flags=re.I)
    text = re.sub(
        r"\bhull of (?:the\s+)?[\"'“”]?[A-Z][A-Za-z-]*(?:-[A-Z][A-Za-z-]*)*[\"'“”]?",
        "hull of a large wooden ship",
        text,
    )
    text = re.sub(
        r"\bpaper scrolls?\b|\brolled scrolls?\b|\bscrolls? with wooden rollers?\b",
        "palm-leaf record bundle",
        text,
        flags=re.I,
    )
    text = re.sub(r"\bwith wooden rollers?\b", "", text, flags=re.I)
    text = re.sub(r"\bscrolls?\b", "palm-leaf record bundle", text, flags=re.I)
    text = re.sub(r"\*[^*]+\*", "large wooden ship", text)
    text = re.sub(r"\b[A-Z][A-Za-z]+-[A-Z][A-Za-z]+\b", "large wooden ship", text)
    replacements = {
        r"\bslender\b": "young",
        r"\blean\b": "young",
        r"\bmuscular\b": "strong",
        r"\bbroad-shouldered\b": "sturdy",
        r"\bshort waist-cloth\b": "plain draped cotton garment",
        r"\bwaist-cloth\b": "plain draped cotton garment",
        r"\bwaist-wrap\b": "plain draped cotton garment",
        r"\btunic\b": "draped cotton garment",
        r"\bshirt\b": "draped cotton garment",
        r"\bcollar(?:ed)?\b": "plain",
        r"\bbelt pouch\b": "cloth money bag tucked at the waist",
        r"\bbelt pouches\b": "cloth money bags tucked at the waist",
        r"\bpointing accusingly\b": "gesturing sternly",
        r"\baccusingly\b": "sternly",
        r"\bnaval officer\b": "adult ship navigator",
        r"\bofficer\b": "navigator",
        r"\bcommander\b": "ship leader",
        r"\bfury\b": "stern concern",
        r"\bangrily\b": "sternly",
        r"\bthreatening\b": "tense",
        r"\bstraining against\b": "rowing through",
        r"\bburning morning fog\b": "sunlit thinning morning fog",
        r"\bburning fog\b": "sunlit thinning fog",
        r"\bburning away\b": "lifting",
    }
    for pattern, repl in replacements.items():
        text = re.sub(pattern, repl, text, flags=re.I)
    if re.search(r"\b(person|people|apprentice|helper|master|commander|worker|rower|Selvi|Chinna)\b", text, re.I):
        text += (
            " All visible people wear unstitched draped or wrapped period cotton; "
            "no modern shirts, collars, buttons, pockets, wristwatches, caps, uniforms, "
            "modern belts, leather pouches, printed cloth, ship names, hull lettering, or readable lettering. "
            "If manuscripts appear, use palm-leaf strips or bundles with abstract marks, "
            "never paper scrolls, wooden rollers, large pseudo-letters, or page numbers."
        )
    if re.search(r"\bcoins?\b", text, re.I):
        text += (
            " Coins should be simple small metal disks resting in hands, a pouch, "
            "or on the ground, with only abstract fish-like marks; no readable "
            "symbols, no floating coin columns, no vertical streams of coins, "
            "and no banner-like strips of marked metal."
        )
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace(" ,", ",").replace(" .", ".")
    return text


async def _generate_character_sheet(
    pages: list[Page],
    empire: Any,
    gemini: GeminiClient,
    settings: Settings,
) -> dict[str, str]:
    """Use Gemini to generate a locked character casting sheet from story text."""
    from app.pipeline.prompts import CHARACTER_SHEET_SYSTEM

    all_text = "\n\n".join(f"--- PAGE {p.number} ---\n{p.content or ''}" for p in pages)
    # Truncate if too long
    if len(all_text) > 6000:
        all_text = all_text[:6000] + "..."

    empire_context = f"Empire: {empire.name}\nTime period: {empire.time_period}\nRegion: {empire.region}"
    user_prompt = f"{empire_context}\n\nSTORY PAGES:\n{all_text}\n\nGenerate the character casting sheet now."

    try:
        response = await _generate_text_model(
            settings=settings,
            model=settings.flash_model,
            system_prompt=CHARACTER_SHEET_SYSTEM,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2048,
            response_mime_type="text/plain",
            thinking_budget=settings.gemini_image_prompt_thinking_budget,
            think=False,
        )
    except Exception:
        return {}

    if not response:
        return {}

    # Parse the character sheet
    sheet: dict[str, str] = {}
    current_name: str | None = None
    current_lines: list[str] = []

    for line in response.splitlines():
        line_stripped = line.strip()
        if not line_stripped:
            continue
        if line_stripped.upper().startswith("CHARACTER:"):
            if current_name and current_lines:
                sheet[current_name] = " ".join(current_lines).strip()
            current_name = line_stripped.split(":", 1)[1].strip()
            current_lines = []
        elif current_name is not None:
            current_lines.append(line_stripped)

    if current_name and current_lines:
        sheet[current_name] = " ".join(current_lines).strip()

    return sheet


def _outline_page_by_number(outline_pages: list[Any]) -> dict[int, dict[str, Any]]:
    """Build a lookup from page_number to outline page dict."""
    mapping: dict[int, dict[str, Any]] = {}
    for p in outline_pages:
        if isinstance(p, dict):
            pn = p.get("page_number", 0)
            if pn:
                mapping[int(pn)] = p
    return mapping


async def _generate_one_image_prompt(
    page: Page,
    empire: Any,
    gemini: GeminiClient,
    settings: Settings,
    outline_page: dict[str, Any] | None = None,
    character_sheet: dict[str, str] | None = None,
    story_bible: dict[str, Any] | None = None,
) -> tuple[int, str]:
    """Generate a single image prompt. Returns (page_number, prompt)."""
    empire_name = empire.name
    time_period = empire.time_period
    capital_str = ", ".join(empire.capital) if empire.capital else empire_name
    material_culture_parts = [
        f"Region: {empire.region}",
        f"Time period: {time_period}",
        f"Capital/key locations: {capital_str}",
    ]
    if empire.overview:
        material_culture_parts.append(f"Context: {empire.overview[:300]}")
    material_culture = "\n".join(material_culture_parts)

    # Prefer outline scene data for the actual visual description
    if outline_page and isinstance(outline_page, dict):
        scene_desc = _outline_text(outline_page.get("scene_description")).strip()
        key_chars = outline_page.get("key_characters", [])
        key_character_names = [_outline_text(c) for c in key_chars] if isinstance(key_chars, list) else [_outline_text(key_chars)]
        emotional_tone = _outline_text(outline_page.get("emotional_tone") or "appropriate for page content")
        plot_turn = _outline_text(outline_page.get("plot_turn")).strip()
        what_could_go_wrong = _outline_text(outline_page.get("what_could_go_wrong")).strip()
        # Build a richer scene description from outline data
        scene_parts = [scene_desc] if scene_desc else []
        if plot_turn:
            scene_parts.append(f"Plot action: {plot_turn}")
        if what_could_go_wrong:
            scene_parts.append(f"Tension: {what_could_go_wrong}")
        if scene_parts:
            scene_desc = " | ".join(scene_parts)
        if not scene_desc:
            scene_desc = f"Scene from page {page.number}"
    else:
        scene_desc = page.image_description or f"Scene from page {page.number}"
        key_character_names = []
        emotional_tone = "appropriate for page content"

    if isinstance(story_bible, dict):
        protagonist = story_bible.get("protagonist", {})
        if isinstance(protagonist, dict):
            protagonist_name = str(protagonist.get("name") or "").strip()
            if (
                protagonist_name
                and re.search(rf"\b{re.escape(protagonist_name)}\b", page.content or "")
                and protagonist_name not in key_character_names
            ):
                key_character_names.insert(0, protagonist_name)

    # Build character descriptions: only characters actually present on this page
    character_descriptions = _character_descriptions_for_image(
        page,
        character_sheet,
        key_character_names,
    )
    required_visual_anchors = _image_required_anchors(
        page=page,
        outline_page=outline_page,
        story_bible=story_bible,
        key_character_names=key_character_names,
        character_descriptions=character_descriptions,
    )

    # Build a concise scene description from the middle excerpt — do not use
    # only the outline scene_description because page prose may contain better
    # concrete materials and action.
    middle_excerpt = _extract_middle_excerpt(page.content or "", start_words=20, length_words=80)
    payoff_excerpt = _extract_visual_payoff_excerpt(page.content or "", length_words=100)
    if payoff_excerpt and scene_desc:
        scene_summary = (
            "Preferred visual payoff from page prose, illustrate this moment "
            f"instead of pure confrontation: {payoff_excerpt}\n"
            f"Outline context: {scene_desc}"
        )
    elif payoff_excerpt:
        scene_summary = payoff_excerpt
    elif middle_excerpt and scene_desc:
        scene_summary = (
            f"Primary scene: {scene_desc}\n"
            f"Concrete page texture, not extra characters: {middle_excerpt}"
        )
    elif middle_excerpt:
        scene_summary = middle_excerpt
    else:
        scene_summary = scene_desc

    image_user_prompt = IMAGE_PROMPT_USER.format(
        scene_description=scene_summary,
        required_visual_anchors=required_visual_anchors,
        character_descriptions=character_descriptions,
        emotional_tone=emotional_tone,
        material_culture=material_culture,
    )

    for attempt in range(3):
        try:
            if is_gemini_model(settings.image_prompt_model):
                prompt = await gemini.generate(
                    model=settings.image_prompt_model,
                    system_prompt=IMAGE_PROMPT_SYSTEM,
                    user_prompt=image_user_prompt,
                    temperature=settings.image_prompt_temperature,
                    max_tokens=settings.image_prompt_max_tokens,
                    response_mime_type="text/plain",
                    thinking_budget=settings.image_prompt_thinking_budget,
                )
            else:
                llm = StoryLLMClient(settings)
                response = await llm.write_story(
                    system_prompt=IMAGE_PROMPT_SYSTEM,
                    user_prompt=image_user_prompt,
                    model=settings.image_prompt_model,
                    temperature=settings.image_prompt_temperature,
                    max_tokens=settings.image_prompt_max_tokens,
                    think=settings.image_prompt_think,
                    response_format=None,
                    thinking_budget=settings.image_prompt_thinking_budget,
                )
                prompt = str(response.get("content", "") or "")
            if prompt and len(prompt.strip()) > 20:
                prompt = _sanitize_image_prompt_for_imagen(prompt.strip())
                logger.info(
                    "generate_image_prompts.page",
                    page=page.number,
                    model=settings.image_prompt_model,
                    prompt_length=len(prompt),
                )
                return (page.number, prompt)
        except Exception as e:
            logger.warning(
                "generate_image_prompts.retry",
                page=page.number,
                attempt=attempt + 1,
                error=str(e),
            )
            if attempt < 2:
                await asyncio.sleep(1)

    fallback = _fallback_image_prompt(empire, page)
    logger.warning("generate_image_prompts.fallback_used", page=page.number)
    return (page.number, fallback)


async def generate_image_prompts(state: StoryState) -> dict[str, Any]:
    """Generate Imagen-ready image prompts for selected pages (parallel)."""
    empire = state.get("empire")
    if empire is None:
        return {"error": "Empire not loaded", "generation_status": "failed"}

    pages = state.get("pages", [])
    if not pages:
        return {"error": "No pages to generate images for", "generation_status": "failed"}

    settings = get_settings()
    gemini = GeminiClient(settings)

    # Parse outline to get per-page scene descriptions
    outline = _parse_json(state.get("outline", "{}"))
    outline_pages: list[Any] = []
    if isinstance(outline, dict):
        outline_pages = outline.get("pages", [])
    elif isinstance(outline, list):
        outline_pages = outline
    outline_by_page = _outline_page_by_number(outline_pages)

    image_pages = _select_image_pages(pages)

    # Build character sheet from all pages for consistent appearance
    character_sheet = await _generate_character_sheet(pages, empire, gemini, settings)
    if not character_sheet:
        # Fallback to heuristic extraction
        character_sheet = _build_character_sheet_from_pages(pages)
    logger.info("generate_image_prompts.character_sheet", characters=list(character_sheet.keys()))

    # Generate all prompts concurrently
    results = await asyncio.gather(*[
        _generate_one_image_prompt(
            page, empire, gemini, settings,
            outline_page=outline_by_page.get(page.number),
            character_sheet=character_sheet,
            story_bible=state.get("story_bible", {}),
        )
        for page in image_pages
    ])

    prompt_by_page = dict(results)
    image_prompts = [prompt_by_page[page.number] for page in image_pages]

    # Attach prompts to pages
    updated_pages: list[Page] = list(pages)
    for page_idx, page in enumerate(pages):
        if page in image_pages:
            prompt = prompt_by_page.get(page.number)
            if prompt:
                updated_page = updated_pages[page_idx]
                op = outline_by_page.get(page.number, {})
                # Use outline scene_description as image_description if available
                desc = op.get("scene_description", "") if op else ""
                if not desc:
                    desc = page.image_description or f"Scene from page {page.number}"
                updated_pages[page_idx] = Page(
                    number=updated_page.number,
                    content=updated_page.content,
                    word_count=updated_page.word_count,
                    image_url=updated_page.image_url,
                    image_placement="full-bleed",
                    image_prompt=prompt,
                    image_alt_text=f"Illustration for page {page.number}",
                    image_description=desc if page in image_pages else None,
                )

    logger.info("generate_image_prompts.done", prompts=len(image_prompts))

    return {
        "image_prompts": image_prompts,
        "pages": updated_pages,
        "generation_status": "generating",
        "error": None,
    }


async def image_qa(state: StoryState) -> dict[str, Any]:
    """Validate image prompts before generation."""
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]

    image_prompts = state.get("image_prompts", [])
    if not image_prompts:
        logger.warning("image_qa.no_prompts")
        return {
            "image_qa_score": 0.0,
            "image_qa_passed": False,
            "image_qa_report": {"error": "No image prompts to validate"},
        }

    settings = get_settings()
    gemini = GeminiClient(settings)

    reports: list[dict[str, Any]] = []
    all_scores: list[float] = []

    for i, prompt in enumerate(image_prompts):
        user_prompt = IMAGE_QA_USER.format(empire_name=empire_name, prompt=prompt)
        messages = [
            {"role": "system", "content": IMAGE_QA_SYSTEM},
            {"role": "user", "content": user_prompt},
        ]

        try:
            content = await _generate_text_model(
                settings=settings,
                model=settings.qa_model,
                system_prompt=IMAGE_QA_SYSTEM,
                user_prompt=user_prompt,
                temperature=_qa_model_temperature(settings),
                max_tokens=1024,
                response_mime_type="application/json",
                thinking_budget=settings.gemini_qa_thinking_budget,
                think=settings.qa_think,
            )
            report = _parse_json(content)

            if report.get("_parse_fallback"):
                report = {"overall_score": 0.5, "passed": False, "issues": ["Parse failed"]}

            all_scores.append(float(report.get("overall_score", 0.5)))
            reports.append(report)

        except Exception as e:
            logger.error("image_qa.error", prompt_index=i, error=str(e))
            all_scores.append(0.0)
            reports.append({"overall_score": 0.0, "passed": False, "issues": [str(e)]})

    passed = _image_qa_passes(reports)
    avg_score = sum(all_scores) / len(all_scores) if all_scores else 0.0

    logger.info("image_qa.done", avg_score=round(avg_score, 3), passed=passed, prompts=len(image_prompts))

    return {
        "image_qa_score": round(avg_score, 4),
        "image_qa_passed": passed,
        "image_qa_report": {
            "prompts_evaluated": len(image_prompts),
            "individual_reports": reports,
            "average_score": avg_score,
            "passed": passed,
        },
    }


def image_qa_router(state: StoryState) -> Literal["generate_images", "save_failed"]:
    """Route after image QA: proceed to generation or fail."""
    if state.get("error"):
        return "save_failed"

    image_prompts = state.get("image_prompts", [])
    if not image_prompts:
        logger.warning("image_qa_router.no_prompts — proceeding anyway (advisory guardrail)")
        return "generate_images"

    if state.get("image_qa_passed", False):
        return "generate_images"

    logger.warning("image_qa_router.failed — proceeding anyway (advisory guardrail)")
    return "generate_images"


def _image_visual_qa_passes(report: dict[str, Any], *, threshold: float) -> bool:
    """Return whether a generated image is usable for a children's storybook.

    This is intentionally a sanity gate, not a museum-grade art-direction pass.
    Slightly playful style, harmless composition drift, or a missing secondary
    gesture can pass. We block only clear reader-facing failures: unrelated
    scene, wrong central object, swapped character role/gender, readable text,
    modern artifacts, or wrong manuscript material.
    """
    try:
        score = float(report.get("overall_score", 0.0))
    except (TypeError, ValueError):
        score = 0.0
    if 1.0 < score <= 10.0:
        score = score / 10.0
    if report.get("skipped"):
        return True
    if score < threshold:
        return False
    if report.get("role_or_gender_errors"):
        return False

    blocker_terms = (
        "readable text",
        "readable page",
        "page number",
        "number text",
        "visible text",
        "readable lettering",
        "pseudo-lettering",
        "pseudo-script",
        "label",
        "caption",
        "watermark",
        "logo",
        "signature",
        "numeral",
        "wristwatch",
        "watch",
        "modern clock",
        "modern shirt",
        "t-shirt",
        "collared shirt",
        "button-down",
        "buttons",
        "shirt with a collar",
        "shirt with collar",
        "shirt with buttons",
        "pocket",
        "jeans",
        "sneakers",
        "rubber sandal",
        "paper scroll",
        "rolled paper",
        "paper sheet",
        "paper sheets",
        "wooden roller",
        "wooden rollers",
    )
    issue_text = " ".join(
        _feedback_to_text(item).lower()
        for key in ("issues", "missing_anchors", "role_or_gender_errors")
        for item in (report.get(key) or [])
    )
    if any(term in issue_text for term in blocker_terms):
        return False
    if report.get("central_object_present") is False:
        return False
    if report.get("core_action_present") is False:
        return False
    if report.get("missing_anchors"):
        # Missing secondary props or exact gestures should not kill a fun,
        # readable illustration; missing central objects are handled above.
        missing_text = " ".join(
            _feedback_to_text(item).lower()
            for item in (report.get("missing_anchors") or [])
        )
        central_markers = ("central object", "main object", "required prop")
        if any(marker in missing_text for marker in central_markers):
            return False
    return True


def _image_repair_prompt(base_prompt: str, reports: list[dict[str, Any]], attempt: int) -> str:
    """Build a bounded retry prompt from visual-QA feedback.

    The second retry deliberately switches to a close-up/object-focused
    composition when Imagen keeps adding modern clothing or paper-scroll
    artifacts. This preserves story relevance without repeatedly asking for the
    same full-figure scene that already failed visual QA.
    """
    previous_issues = "; ".join(
        _feedback_to_text(issue)
        for report in reports
        for issue in (report.get("issues") or [])[:3]
    )
    issue_text = previous_issues.lower()
    artifact_markers = (
        "modern",
        "shirt",
        "collar",
        "button",
        "pocket",
        "wristwatch",
        "watch",
        "paper scroll",
        "rolled",
        "wooden roller",
        "pseudo",
        "readable",
        "lettering",
        "page number",
        "manuscript",
    )
    if attempt >= 2 and any(marker in issue_text for marker in artifact_markers):
        scene_core = _compact_text(base_prompt, 700)
        return (
            "Grounded Indian historical fiction book illustration, painterly "
            "hand-drawn style, warm muted earth tones, soft natural light, matte "
            "paper texture, close-up object-focused composition, exact page scene "
            "only, NOT photorealistic. Avoid all faces and full human bodies; if people "
            "are needed, show only cropped hands at the edge with no visible shirt, "
            "blouse, collar, button, pocket, sleeve seam, or wrist. Show the core "
            "object/action from this page: "
            f"{scene_core} "
            "For manuscript material, show South Asian palm-leaf strips or tied "
            "palm-leaf bundles with string holes, blank surfaces, and no visible "
            "script marks. No paper sheets, no paper scrolls, no wooden rollers, no "
            "large letters, no pseudo-script, no page numbers, no modern shirts, no "
            "collars, no buttons, no pockets, no wristwatches, no uniforms."
        )
    return (
        f"{base_prompt}\nRegenerate the same page scene with stricter visual anchors. "
        f"Fix these art-direction problems: {previous_issues or 'missing required anchors'}. "
        "Use unstitched draped period cotton only; show palm-leaf strips or bundles "
        "instead of paper scrolls; avoid visible lettering, page numbers, watches, "
        "collars, buttons, and pockets."
    )


def _visual_qa_anchors_for_image_prompt(
    required_visual_anchors: str,
    image_prompt: str,
    attempt: int,
) -> str:
    """Relax repair-attempt anchors to the final prompt's safer composition."""
    if "close-up object-focused composition" in image_prompt.lower():
        return (
            "Repair fallback anchors: accept a close-up object-focused vignette "
            "that is clearly relevant to the page and follows the final image "
            "prompt. Do not require every named character, face, full body, or "
            "the exact confrontation pose from the outline. Required: the central "
            "craft object/action from the prompt must be visible; if manuscripts "
            "appear, they must be palm-leaf strips or tied palm-leaf bundles with "
            "blank or fully abstract non-readable surfaces. Reject modern clothing, "
            "visible shirts/blouses/collars/buttons/pockets/wristwatches, paper "
            "sheets, rolled paper scrolls, wooden rollers, readable text, "
            "pseudo-script, page numbers, labels, or unrelated settings."
        )
    return required_visual_anchors


def _visual_anchors_for_page_state(state: StoryState, page: Page) -> str:
    """Rebuild visual anchors for post-generation image QA."""
    outline = _parse_json(state.get("outline", "{}"))
    outline_pages: list[Any] = []
    if isinstance(outline, dict):
        outline_pages = outline.get("pages", [])
    elif isinstance(outline, list):
        outline_pages = outline
    outline_by_page = _outline_page_by_number(outline_pages)
    outline_page = outline_by_page.get(page.number, {})
    key_chars = outline_page.get("key_characters", []) if isinstance(outline_page, dict) else []
    key_character_names = [str(c) for c in key_chars] if isinstance(key_chars, list) else [str(key_chars)]
    return _image_required_anchors(
        page=page,
        outline_page=outline_page,
        story_bible=state.get("story_bible", {}),
        key_character_names=key_character_names,
        character_descriptions="Use the exact roles, age bands, and clothing already encoded in the final image prompt.",
    )


async def _visual_qa_generated_image(
    *,
    page: Page,
    image_bytes: bytes,
    image_prompt: str,
    required_visual_anchors: str,
    gemini: GeminiClient,
    settings: Settings,
) -> dict[str, Any]:
    """Run Gemini multimodal visual QA, proceeding if unavailable."""
    if not settings.image_visual_qa_enabled:
        return {"skipped": "disabled", "passed": True, "overall_score": 1.0}
    try:
        raw = await gemini.generate_with_image(
            model=settings.gemini_text_model,
            system_prompt=IMAGE_VISUAL_QA_SYSTEM,
            user_prompt=IMAGE_VISUAL_QA_USER.format(
                page_number=page.number,
                image_description=page.image_description or f"Page {page.number} illustration",
                required_visual_anchors=required_visual_anchors,
                image_prompt=image_prompt,
            ),
            image_bytes=image_bytes,
            image_mime_type=content_type_for_image(image_bytes),
            temperature=settings.gemini_qa_temperature,
            max_tokens=2048,
            response_mime_type="application/json",
            thinking_budget=settings.gemini_qa_thinking_budget,
        )
        report = _parse_json(raw)
        if report.get("_parse_fallback"):
            logger.warning("image_visual_qa.parse_failed", page=page.number)
            return {"skipped": "parse_failed", "passed": True, "overall_score": 1.0}
        try:
            report["overall_score"] = float(report.get("overall_score", 0.0))
        except (TypeError, ValueError):
            report["overall_score"] = 0.0
        if 1.0 < report["overall_score"] <= 10.0:
            report["overall_score"] = report["overall_score"] / 10.0
        report.setdefault("passed", report["overall_score"] >= settings.image_visual_qa_threshold)
        return report
    except Exception as e:
        logger.warning("image_visual_qa.unavailable", page=page.number, error=str(e)[:200])
        return {
            "skipped": "unavailable",
            "passed": True,
            "overall_score": 1.0,
            "error": str(e)[:300],
        }


async def _generate_one_image(
    page: Page,
    empire_id: str,
    story_id: str,
    imagen: ImagenClient,
    storage: StorageService,
    gemini: GeminiClient,
    settings: Settings,
    required_visual_anchors: str,
) -> tuple[int, str | None, list[dict[str, Any]]]:
    """Generate, visually validate, and upload one image."""
    if not page.image_prompt:
        return (page.number, None, [{"skipped": "no_prompt"}])

    reports: list[dict[str, Any]] = []
    prompt = page.image_prompt
    try:
        for attempt in range(settings.image_visual_qa_max_retries + 1):
            image_prompt = prompt
            if attempt:
                image_prompt = _image_repair_prompt(prompt, reports, attempt)
            images = await imagen.generate_image(image_prompt)
            if not images:
                reports.append({"attempt": attempt + 1, "passed": False, "issues": ["Imagen returned no images"]})
                continue
            image_bytes = images[0]
            visual_report = await _visual_qa_generated_image(
                page=page,
                image_bytes=image_bytes,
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
            if _image_visual_qa_passes(
                visual_report,
                threshold=settings.image_visual_qa_threshold,
            ):
                url = await storage.upload_image(
                    image_bytes=image_bytes,
                    empire_id=empire_id,
                    story_id=story_id,
                    page_number=page.number,
                    content_type=content_type_for_image(image_bytes),
                )
                url_text = str(url)
                logger.info("generate_images.page_done", page=page.number, url=url_text[:80])
                return (page.number, url_text, reports)
            logger.warning(
                "generate_images.visual_qa_rejected",
                page=page.number,
                attempt=attempt + 1,
                score=visual_report.get("overall_score"),
                issues=visual_report.get("issues", [])[:3],
            )
        logger.warning("generate_images.visual_qa_failed_all", page=page.number)
        return (page.number, None, reports)
    except Exception as e:
        logger.error("generate_images.page_error", page=page.number, error=str(e))
        reports.append({"passed": False, "error": str(e), "issues": [str(e)]})
        return (page.number, None, reports)


async def generate_images(state: StoryState) -> dict[str, Any]:
    """Generate images using Imagen and upload to GCS."""
    empire = state.get("empire")
    if empire is None:
        return {"error": "Empire not loaded", "generation_status": "failed"}

    pages = state.get("pages", [])
    if not pages:
        return {"error": "No pages for image generation", "generation_status": "failed"}

    settings = get_settings()
    imagen = ImagenClient(settings)
    storage = StorageService(settings)
    gemini = GeminiClient(settings)

    pages_with_prompts = [p for p in pages if p.image_prompt]
    if not pages_with_prompts:
        logger.info("generate_images.no_prompts — skipping")
        return {
            "image_urls": [],
            "pages": pages,
            "generation_status": "generating",
        }

    story_id = state.get("story_id", "unknown")
    empire_id = state["empire_id"]
    anchors_by_page = {
        page.number: _visual_anchors_for_page_state(state, page)
        for page in pages_with_prompts
    }

    # Generate sequentially. The Gemini image endpoints are quota-sensitive, and
    # concurrent calls can also race the underlying client lifecycle.
    results = []
    for index, page in enumerate(pages_with_prompts):
        results.append(
            await _generate_one_image(
                page,
                empire_id,
                story_id,
                imagen,
                storage,
                gemini,
                settings,
                anchors_by_page.get(page.number, ""),
            )
        )
        if index < len(pages_with_prompts) - 1 and settings.image_generation_pause_seconds:
            await asyncio.sleep(settings.image_generation_pause_seconds)

    url_by_page = {num: url for num, url, _reports in results if url}
    image_urls = [url for _num, url, _reports in results if url]
    visual_reports = {
        str(num): {
            "url": url,
            "reports": reports,
            "required_visual_anchors": anchors_by_page.get(num, ""),
        }
        for num, url, reports in results
    }

    # Update pages with URLs
    updated_pages: list[Page] = list(pages)
    for idx, page in enumerate(pages):
        if page.number in url_by_page:
            updated_page = updated_pages[idx]
            updated_pages[idx] = Page(
                number=updated_page.number,
                content=updated_page.content,
                word_count=updated_page.word_count,
                image_url=url_by_page[page.number],
                image_placement=updated_page.image_placement or "full-bleed",
                image_prompt=updated_page.image_prompt,
                image_alt_text=updated_page.image_alt_text,
                image_description=updated_page.image_description,
            )

    logger.info("generate_images.done", generated=len(image_urls))

    return {
        "image_urls": image_urls,
        "image_visual_qa_report": {
            "enabled": settings.image_visual_qa_enabled,
            "threshold": settings.image_visual_qa_threshold,
            "pages": visual_reports,
        },
        "pages": updated_pages,
        "generation_status": "approved",
        "error": None,
    }


def _full_text_from_pages(pages: list[Page], max_words: int = 12000) -> str:
    """Return compact full text for memory/editor prompts."""
    parts: list[str] = []
    total = 0
    for page in pages:
        words = page.content.split()
        if total >= max_words:
            break
        allowed = max_words - total
        excerpt = " ".join(words[:allowed])
        parts.append(f"--- PAGE {page.number} ---\n{excerpt}")
        total += min(len(words), allowed)
    return "\n\n".join(parts)


def _story_memory_fallback(state: StoryState) -> dict[str, Any]:
    """Build deterministic story memory if LLM distillation fails."""
    story_bible = state.get("story_bible", {}) or {}
    protagonist_raw = story_bible.get("protagonist", {}) if isinstance(story_bible, dict) else {}
    protagonist = protagonist_raw if isinstance(protagonist_raw, dict) else {}
    entities = story_bible.get("named_entities", {}) if isinstance(story_bible, dict) else {}
    anchors = story_bible.get("historical_anchors", []) if isinstance(story_bible, dict) else []
    story_engine_raw = (
        story_bible.get("story_engine", {}) if isinstance(story_bible, dict) else {}
    )
    story_engine = story_engine_raw if isinstance(story_engine_raw, dict) else {}
    outline = _parse_json(state.get("outline", "{}"))
    pages = outline.get("pages", []) if isinstance(outline, dict) else []
    actual_page_count = len(state.get("pages", []) or pages)
    settings_text = []
    conflict_text = []
    climax_text = ""
    if isinstance(pages, list):
        for p in pages[:3]:
            if isinstance(p, dict):
                settings_text.append(str(p.get("scene_description", "")))
                conflict_text.append(str(p.get("what_could_go_wrong", "")))
        if pages and isinstance(pages[-1], dict):
            climax_text = str(pages[-1].get("plot_turn", "") or pages[-1].get("scene_description", ""))

    return {
        "title": state.get("title", ""),
        "subtitle": state.get("subtitle", ""),
        "empire_id": state.get("empire_id", ""),
        "protagonist_role": str(
            protagonist.get("role", "")
            or protagonist.get("occupation", "")
            or protagonist.get("want", "")
            or protagonist.get("name", "")
        ),
        "protagonist_age": protagonist.get("age") if isinstance(protagonist, dict) else None,
        "main_setting": _compact_text(" ".join(settings_text), 300),
        "central_object": entities.get("main_object", "") if isinstance(entities, dict) else "",
        "conflict_type": _compact_text(" ".join(conflict_text), 300),
        "antagonist_type": "",
        "relationship_core": "; ".join(story_bible.get("important_relationships", [])[:2])
        if isinstance(story_bible.get("important_relationships", []), list)
        else "",
        "emotional_arc": str(protagonist.get("growth", "") if isinstance(protagonist, dict) else ""),
        "climax_mechanism": _compact_text(climax_text, 300),
        "page_count": actual_page_count,
        "story_shape": _story_shape_for_page_count(actual_page_count),
        "story_engine": story_engine,
        "social_world": _compact_text(str(story_engine.get("social_world", "")), 240),
        "conflict_engine": _compact_text(str(story_engine.get("conflict_engine", "")), 240),
        "resolution_mode": _compact_text(str(story_engine.get("resolution_mode", "")), 240),
        "authority_mode": _compact_text(str(story_engine.get("authority_mode", "")), 240),
        "similarity_risk": _compact_text(str(story_engine.get("similarity_risk", "")), 240),
        "historical_motifs": anchors[:8] if isinstance(anchors, list) else [],
        "keywords": sorted(_story_brief_keywords(
            f"{state.get('title', '')} {state.get('summary', '')} {json.dumps(story_bible, ensure_ascii=False)}"
        ))[:20],
        "plot_summary": _compact_text(state.get("summary", ""), 800),
    }


async def _generate_story_memory(state: StoryState) -> dict[str, Any]:
    """Generate compact story memory with Gemini, falling back deterministically."""
    if state.get("story_memory"):
        return dict(state["story_memory"])

    settings = get_settings()
    gemini = GeminiClient(settings)
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state.get("empire_id", "")) if empire else state.get("empire_id", "")
    pages = state.get("pages", [])

    fallback = _story_memory_fallback(state)
    try:
        raw = await _generate_text_model(
            settings=settings,
            model=settings.qa_model,
            system_prompt=STORY_MEMORY_SYSTEM,
            user_prompt=STORY_MEMORY_USER.format(
                empire_name=empire_name,
                title=state.get("title", ""),
                subtitle=state.get("subtitle", ""),
                summary=state.get("summary", ""),
                story_bible=json.dumps(state.get("story_bible", {}), ensure_ascii=False, indent=2),
                full_text=_full_text_from_pages(pages, max_words=8000),
            ),
            temperature=0.2,
            max_tokens=4096,
            response_mime_type="application/json",
            thinking_budget=0,
            think=False,
        )
        parsed = _parse_json(raw)
        memory = fallback if parsed.get("_parse_fallback") else {**fallback, **parsed}
    except Exception as e:
        logger.warning("story_memory.generate_failed", error=str(e))
        memory = fallback

    memory.update(
        {
            "title": state.get("title", ""),
            "subtitle": state.get("subtitle", ""),
            "empire_id": state.get("empire_id", ""),
            "target_age": state.get("target_age", 14),
            "qa_score": state.get("qa_score", 0.0),
            "page_count": len(pages),
            "story_shape": _story_shape_for_page_count(len(pages)),
            "generation_status": state.get("generation_status", ""),
        }
    )
    cleaned_memory = _clean_outline_text_values(memory, empire=empire)
    return cleaned_memory if isinstance(cleaned_memory, dict) else memory


async def save_story(state: StoryState) -> dict[str, Any]:
    """Save the completed story to Firestore and update empire stats."""
    settings = get_settings()
    firestore = FirestoreService(settings)

    pages = state.get("pages", [])
    story_id = state.get("story_id", str(uuid.uuid4()))
    empire_id = state["empire_id"]

    # Build QaReport objects
    qa_reports_raw = state.get("qa_reports", [])
    qa_reports: list[QaReport] = []
    for report in qa_reports_raw:
        try:
            if isinstance(report, QaReport):
                qa_reports.append(report)
            elif isinstance(report, dict):
                qa_reports.append(QaReport(
                    agent_name=report.get("agent_name", "Unknown"),
                    model=report.get("model"),
                    score=float(report.get("score", 0)),
                    passed=bool(report.get("passed", False)),
                    feedback=report.get("feedback"),
                    suggested_revisions=report.get("suggested_revisions", []),
                ))
        except Exception:
            logger.warning("save_story.qa_report_invalid", report=str(report)[:100])

    # Determine cover image
    cover_image_url: str | None = None
    for page in pages:
        if page.image_url:
            cover_image_url = page.image_url
            break

    story = Story(
        id=story_id,
        empire_id=empire_id,
        title=state.get("title", "Untitled"),
        subtitle=state.get("subtitle"),
        summary=state.get("summary", ""),
        genre_tags=state.get("genre_tags", []),
        target_age=state.get("target_age", 14),
        pages=pages,
        cover_image_url=cover_image_url,
        qa_score=state.get("qa_score", 0.0),
        qa_reports=qa_reports,
        generation_status="published",
        revision_count=state.get("revision_count", 0),
        published_at=datetime.now(UTC),
    )

    try:
        await firestore.create_story(story)
        await firestore.increment_published_story_count(empire_id)
        logger.info("save_story.done", story_id=story_id, pages=len(pages))
    except Exception as e:
        logger.error("save_story.firestore_error", error=str(e))
        return {
            "error": f"Failed to save story: {e}",
            "generation_status": "failed",
        }

    story_memory: dict[str, Any] = {}
    try:
        story_memory = await _generate_story_memory(
            {**state, "generation_status": "published"}
        )
        await firestore.create_story_memory(story_id, story_memory)
    except Exception as e:
        logger.warning("save_story.memory_save_failed", story_id=story_id, error=str(e))

    return {
        "story_id": story_id,
        "story_memory": story_memory or state.get("story_memory", {}),
        "generation_status": "published",
        "error": None,
    }


async def save_failed(state: StoryState) -> dict[str, Any]:
    """Save failed story attempt to the failedStories collection."""
    settings = get_settings()
    firestore = FirestoreService(settings)

    story_id = state.get("story_id", "")
    if not story_id:
        story_id = str(uuid.uuid4())
        state["story_id"] = story_id

    pages = state.get("pages", [])
    error = state.get("error") or "Unknown failure"

    # Build QaReports from partial data
    qa_reports_raw = state.get("qa_reports", [])
    qa_reports: list[QaReport] = []
    for report in qa_reports_raw:
        try:
            if isinstance(report, dict):
                qa_reports.append(QaReport(
                    agent_name=report.get("agent_name", "Unknown"),
                    model=report.get("model"),
                    score=float(report.get("score", 0)),
                    passed=bool(report.get("passed", False)),
                    feedback=report.get("feedback"),
                ))
        except Exception:
            continue

    story = Story(
        id=story_id,
        empire_id=state["empire_id"],
        title=state.get("title", "Untitled"),
        subtitle=state.get("subtitle"),
        summary=state.get("summary", ""),
        genre_tags=state.get("genre_tags", []),
        target_age=state.get("target_age", 14),
        pages=pages,
        qa_score=state.get("qa_score", 0.0),
        qa_reports=qa_reports,
        generation_status="failed",
        revision_count=state.get("revision_count", 0),
        failure_reason=error,
    )

    try:
        await firestore.create_failed_story(story)
        logger.info("save_failed.done", story_id=story_id, reason=error[:100])
    except Exception as e:
        logger.error("save_failed.firestore_error", error=str(e))

    story_memory: dict[str, Any] = {}
    if pages:
        try:
            story_memory = await _generate_story_memory(
                {**state, "generation_status": "failed"}
            )
            await firestore.create_story_memory(story_id, story_memory)
        except Exception as e:
            logger.warning("save_failed.memory_save_failed", story_id=story_id, error=str(e))

    return {
        "story_id": story_id,
        "story_memory": story_memory or state.get("story_memory", {}),
        "generation_status": "failed",
        "error": error,
    }
