"""Reusable literary quality checks for generated historical fiction."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from typing import Any

_STOPWORDS = {
    "a",
    "an",
    "and",
    "as",
    "at",
    "but",
    "by",
    "for",
    "from",
    "had",
    "has",
    "he",
    "her",
    "his",
    "in",
    "into",
    "it",
    "its",
    "of",
    "on",
    "or",
    "she",
    "that",
    "the",
    "their",
    "then",
    "they",
    "this",
    "to",
    "was",
    "were",
    "with",
}

_YOUTH_AUTHORITY_PATTERNS = (
    r"\b(?:boy|girl|child|teen|apprentice|fourteen-year-old|thirteen-year-old|twelve-year-old)\b.{0,120}\b(?:appointed|made|named|declared|installed)\b.{0,80}\b(?:chief|head|master|commander|minister|judge|official|inspector|collector|keeper of the archive|guild head)\b",
    r"\b(?:royal decree|king's decree|queen's decree)\b.{0,120}\b(?:child|boy|girl|teen|apprentice|fourteen-year-old|thirteen-year-old|twelve-year-old)\b.{0,120}\b(?:authority|command|office|rank|seal)\b",
    r"\b(?:authority over|command over|veto over)\b.{0,100}\b(?:guild|court|army|temple|archive|trade|port|village)\b",
)

_PUBLIC_PROOF_MARKERS = (
    "court",
    "judge",
    "royal judge",
    "public proof",
    "public demonstration",
    "demonstration",
    "proved before",
    "proved in front",
    "assembly",
    "mandapam",
    "verdict",
)

_MODERN_VOICE_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\borganic fibers?\b", "organic fibers"),
    (r"\bfundamental pitch(?:es)?\b", "fundamental pitch"),
    (r"\bfundamental (?:drone|note|tone)\b", "fundamental drone/note/tone"),
    (r"\bfermentation ratios?\b", "fermentation ratio"),
    (r"\bprotein strings?\b", "protein strings"),
    (r"\borganic fats?\b", "organic fats"),
    (r"\bhydrophobic\b", "hydrophobic"),
    (r"\bflat the key\b", "flat the key"),
    (r"\bflatting the key\b", "flatting the key"),
    (r"\bflatting of the key\b", "flatting of the key"),
    (r"\bphysical wave\b", "physical wave"),
    (r"\bviscos(?:ity|ous)\b", "viscosity/viscous"),
    (r"\bnatural frequency\b", "natural frequency"),
    (r"\bprecise frequency\b", "precise frequency"),
    (r"\bhigher harmonics?\b", "higher harmonics"),
    (r"\bmathematical precision\b", "mathematical precision"),
    (r"\bmicro-?tones?\b", "micro-tones"),
    (r"\bdiaphragm\b", "diaphragm"),
    (r"\bambient hum\b", "ambient hum"),
    (r"\bcarbonate\b", "carbonate"),
    (r"\briver ice\b", "river ice"),
    (r"\bcalibrat(?:e|es|ed|ing|ion)\b", "calibrate/calibration"),
    (r"\bscientific(?:ally)?\b", "scientific/scientifically"),
    (r"\btechnical(?:ly)?\b", "technical/technically"),
    (r"\bnon-destructive\b", "non-destructive"),
    (r"\bthermal expansion\b", "thermal expansion"),
    (r"\bresonance frequency\b", "resonance frequency"),
    (r"\bacoustic resonance\b", "acoustic resonance"),
)

_EXPLANATION_MATERIAL_TERMS = (
    "ash",
    "bronze",
    "clay",
    "coir",
    "copper",
    "curd",
    "dye",
    "fiber",
    "fibers",
    "fibre",
    "fibres",
    "granite",
    "iron",
    "lime",
    "metal",
    "oil",
    "plaster",
    "resin",
    "rope",
    "silt",
    "stone",
    "timber",
    "wax",
    "wood",
)

_EXPLANATION_CONNECTORS = (
    "because",
    "cannot",
    "does not",
    "doesn't",
    "fails",
    "hardens",
    "holds",
    "if",
    "means",
    "must",
    "proves",
    "seals",
    "shows",
    "softens",
    "so that",
    "turns",
    "when",
    "would",
)

_TEEN_CLARITY_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\bthe luxury of\b", "the luxury of"),
    (r"\bstructural integrity\b", "structural integrity"),
    (r"\bmechanism\b", "mechanism"),
    (r"\bprocess\b", "process"),
    (r"\bdata\b", "data"),
    (r"\bnot merely\b", "not merely"),
    (r"\bfundamental\b", "fundamental"),
    (r"\bin practical terms\b", "in practical terms"),
)

_AI_CLICHE_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\bin the heart of\b", "in the heart of"),
    (r"\bat the heart of\b", "at the heart of"),
    (r"\b(?:rich\s+)?tapestry\b", "tapestry"),
    (r"\bdelve(?:s|d|ing)?\b", "delve"),
    (r"\bjourney unfolds\b", "journey unfolds"),
    (r"\bembark(?:s|ed|ing)? on (?:a |an )?journey\b", "embark on a journey"),
    (r"\bbustling\b", "bustling"),
    (r"\bvibrant\b", "vibrant"),
    (r"\btestament to\b", "testament to"),
    (r"\bbeacon(?:s)? of\b", "beacon of"),
    (r"\bresilien(?:ce|t)\b", "resilience"),
    (r"\bluminous\b", "luminous"),
    (r"\brealm\b", "realm"),
    (r"\bpoignant(?:ly)?\b", "poignant"),
    (r"\bsymphony of\b", "symphony of"),
    (r"\bcascade of\b", "cascade of"),
    (r"\bwhimsical\b", "whimsical"),
)

_FORMAL_CONNECTOR_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\bmoreover\b", "moreover"),
    (r"\bfurthermore\b", "furthermore"),
    (r"\bundoubtedly\b", "undoubtedly"),
    (r"\bundeniably\b", "undeniably"),
    (r"\bin conclusion\b", "in conclusion"),
    (r"\bin summary\b", "in summary"),
    (r"\bit was clear that\b", "it was clear that"),
)

_ABSTRACT_CLOSER_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\bnot just [^.!?]{1,90}\bbut\b", "not just X but Y"),
    (r"\bin that moment\b", "in that moment"),
    (r"\bfor the first time\b", "for the first time"),
    (r"\bsomething inside (?:him|her|them) changed\b", "something inside changed"),
    (
        r"\bthe (?:silence|air|room|courtyard|river|sea) changed\b",
        "the silence/air changed",
    ),
    (
        r"\bthe weight of (?:the )?(?:record|truth|choice|promise|secret)\b",
        "the weight of the abstract noun",
    ),
    (
        r"\b(?:he|she|they) (?:would|could) never (?:forget|be the same)\b",
        "would never forget/be the same",
    ),
)

_ECHOED_IMAGE_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\bdry mud\b", "dry mud"),
    (r"\bheld breath\b", "held breath"),
    (r"\bcold iron\b", "cold iron"),
    (r"\bwhite milk\b", "white milk"),
    (r"\bold teeth\b", "old teeth"),
)


def story_text_sha(pages: list[dict[str, Any]]) -> str:
    """Identify the exact prose a review covered; page breaks do not count."""
    words = " ".join(str(page.get("content") or "") for page in pages).split()
    return hashlib.sha256(" ".join(words).encode()).hexdigest()[:16]


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z][a-z'-]*", text.lower())


def _compact(value: Any) -> str:
    if isinstance(value, str):
        return re.sub(r"\s+", " ", value).strip().lower()
    if isinstance(value, list):
        return " ".join(_compact(item) for item in value)
    if isinstance(value, dict):
        return " ".join(_compact(item) for item in value.values())
    return ""


def _split_sentences(text: str) -> list[str]:
    """Split prose into rough sentences without pulling in a parser."""
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text or "")
        if sentence.strip()
    ]


def find_youth_authority_reward(text: str) -> list[str]:
    """Find endings where a child receives implausibly broad adult power."""
    lower = text.lower()
    hits: list[str] = []
    for pattern in _YOUTH_AUTHORITY_PATTERNS:
        match = re.search(pattern, lower, flags=re.DOTALL)
        if match:
            excerpt = re.sub(r"\s+", " ", match.group(0)).strip()
            hits.append(
                "Implausible youth reward: make recognition supervised, provisional, "
                f"family-wide, or apprenticed instead of broad adult authority ({excerpt[:120]})"
            )
    return hits[:3]


def find_repeated_phrases(text: str, *, min_count: int = 3) -> dict[str, int]:
    """Return repeated prose phrases that are likely to feel mechanical.

    The check intentionally ignores very short/common n-grams. It is advisory:
    repeated names or necessary terms can be accepted by a human reader.
    """
    tokens = _tokenize(text)
    counts: Counter[str] = Counter()
    for size in (4, 5, 6):
        for index in range(0, max(0, len(tokens) - size + 1)):
            gram = tokens[index : index + size]
            content_words = [word for word in gram if word not in _STOPWORDS]
            if len(content_words) < 2:
                continue
            if gram[0] in _STOPWORDS or gram[-1] in _STOPWORDS:
                continue
            counts[" ".join(gram)] += 1
    repeated = {phrase: count for phrase, count in counts.items() if count >= min_count}
    return dict(
        sorted(
            repeated.items(),
            key=lambda item: (-item[1], item[0]),
        )[:8]
    )


_STOCK_IDIOM_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\bheart\s+(?:hammer|pound|thud|race)\w*", "heart hammered/pounded"),
    (r"\bbreath\s+(?:caught|hitch)\w*", "breath caught"),
    (r"\bcaught\s+(?:in\s+)?(?:her|his|their)\s+throat\b", "caught in the throat"),
    (r"\bstomach\s+(?:knot|drop|twist|churn|clench)\w*", "stomach knotted/dropped"),
    (r"\bknot\s+of\s+(?:panic|fear|dread|worry)\b", "knot of panic/fear"),
    (r"\bblood\s+ran\s+cold\b", "blood ran cold"),
    (r"\bpulse\s+(?:quicken|race|pound)\w*", "pulse quickened"),
    (r"\bchill\s+(?:ran|crept|raced)\s+(?:down|up)\b", "a chill ran down"),
    (r"\bwave\s+of\s+(?:relief|panic|fear|dread|nausea)\b", "wave of relief/panic"),
    (r"\bsweat\s+(?:break|broke|beading|beaded)\b", "sweat broke out"),
    (r"\beyes\s+(?:widen|went\s+wide)\w*", "eyes widened"),
)

_NUMBER_WORDS_1_TO_19 = (
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
)

_DISTANCE_UNITS = (
    "kadam",
    "league",
    "leagues",
    "yojana",
    "yojanas",
    "kos",
)

_DIALOGUE_TAG_TIC_PATTERNS: tuple[tuple[str, str], ...] = (
    (
        r"\b(?:said|asked|called|shouted|yelled|cried|whispered|replied|muttered|demanded|barked),\s+(?:his|her|their)\s+voice\b",
        "dialogue tag plus voice modifier",
    ),
    (
        r"\b(?:said|asked|called|shouted|yelled|cried|whispered|replied|muttered|demanded|barked),\s+(?:his|her|their)\s+(?:hands|fingers|face|eyes|mouth|cane|sandals|padukas)\b",
        "dialogue tag plus repeated body/prop modifier",
    ),
)


def find_stock_idioms(text: str) -> list[str]:
    """Flag stock body-reaction idioms that recur within one story.

    These clichés ("heart hammered against her ribs") are the strongest
    AI tell in published output — the n-gram repeat check misses them because
    the surrounding words vary. One use is forgivable; repeats are flagged so
    the line editor replaces them with moment-specific detail.
    """
    lower = text.lower()
    issues: list[str] = []
    for pattern, label in _STOCK_IDIOM_PATTERNS:
        count = len(re.findall(pattern, lower))
        if count >= 2:
            issues.append(
                f"Stock idiom repeated {count} times: '{label}' — keep at most one, "
                "replace the rest with physical detail specific to that moment"
            )
    return issues[:8]


def find_dialogue_tag_tics(text: str) -> list[str]:
    """Flag repeated dialogue-tag templates that make scenes feel generated."""
    issues: list[str] = []
    lower = text.lower()
    for pattern, label in _DIALOGUE_TAG_TIC_PATTERNS:
        count = len(re.findall(pattern, lower, flags=re.IGNORECASE))
        if count >= 2:
            issues.append(
                f"Dialogue tag tic repeated {count} times: '{label}' — simplify tags "
                "or replace them with distinct action beats"
            )
    return issues[:6]


def find_awkward_generated_diction(text: str) -> list[str]:
    """Catch small malformed phrases that model editors often miss.

    These are not grammar-school rules. They target telltale generated wording
    that breaks a reader's flow, such as two incompatible number words welded
    together ("fifteen three spits") or broken idioms from previous edits.
    """
    issues: list[str] = []
    lower = text.lower()
    number_words = "|".join(_NUMBER_WORDS_1_TO_19)
    malformed_number = re.search(
        rf"\b({number_words})\s+({number_words})\b",
        lower,
        flags=re.IGNORECASE,
    )
    if malformed_number:
        issues.append(
            "Awkward generated diction: two number words appear back-to-back "
            f"('{malformed_number.group(0)}'); rewrite as a clear measure or time phrase"
        )
    malformed_measure_time = re.search(
        rf"\b({number_words}|\d+)\s+\w+\s+({number_words}|\d+)\s+"
        r"(?:seasons?|watches|days?|hours?|months?|years?)\s+ago\b",
        lower,
        flags=re.IGNORECASE,
    )
    if malformed_measure_time:
        issues.append(
            "Awkward generated diction: a measurement and a time phrase are welded "
            f"together ('{malformed_measure_time.group(0)}'); rewrite as one clear "
            "measure, e.g. 'fifteen and a half viral at dawn'"
        )
    if re.search(r"\b(?:the\s+)?dry\s+parchment\b", lower):
        issues.append(
            "Awkward generated diction: 'parchment' appears in a palm-leaf context; "
            "use palm leaf, olai, leaf, or surface instead"
        )
    distance_units = "|".join(_DISTANCE_UNITS)
    if re.search(
        rf"\b(?:{number_words}|\d+)\s+(?:{distance_units})\s+of\s+rain\b",
        lower,
        flags=re.IGNORECASE,
    ):
        issues.append(
            "Awkward generated diction: a distance measure is used "
            "to quantify rain; rewrite as a distance walked in rain or as heavy rain"
        )
    if re.search(r"\bthe stone had seated itself perfectly\b", lower):
        issues.append(
            "Explained beat: 'the stone had seated itself perfectly' explains the "
            "successful action after the thud; let the sound and changed water show it"
        )
    if re.search(
        r"\b(?:the\s+)?(?:boy|girl|child)\s+has\s+(?:his|her|their)\s+"
        r"(?:father|grandfather|mother|grandmother|mentor)'s\s+"
        r"(?:eye|eyes|hand|hands|staff|gift|blood)\b",
        lower,
        flags=re.IGNORECASE,
    ):
        issues.append(
            "Adult-validation shortcut: an adult validates the child by lineage "
            "instead of reacting to visible evidence; make adult action follow what "
            "they can see or do"
        )
    stone_failure_metaphors = re.findall(
        r"\b(?:turn(?:s|ed|ing)? to (?:soup|porridge|mud)|"
        r"make mud of|makes mud of|made mud of|"
        r"eat it|eats it|ate it|wash away|washes away|washed away)\b",
        lower,
        flags=re.IGNORECASE,
    )
    if len(stone_failure_metaphors) >= 3:
        issues.append(
            "Awkward generated diction: the same material-failure explanation is "
            "repeated with soup/mud/porridge/wash-away wording; keep the clearest "
            "demonstration and trust the reader afterward"
        )
    return issues[:6]


def find_echoed_image_motifs(text: str) -> list[str]:
    """Find repeated nonessential image motifs that feel accidentally recycled.

    This is intentionally narrow. Recurring objects like a shell, bell, sword, or
    river can be central to the story; repeated decorative images such as "dry
    mud" are usually accidental echoes that make the prose feel machine-made.
    """
    lower = text.lower()
    issues: list[str] = []
    for pattern, label in _ECHOED_IMAGE_PATTERNS:
        count = len(re.findall(pattern, lower, flags=re.IGNORECASE))
        if count >= 2:
            issues.append(
                f"Echoed image motif appears {count} times: '{label}' — keep the "
                "strongest use and vary or remove the later echo"
            )
    return issues[:6]


def find_modern_voice_issues(text: str) -> list[str]:
    """Find modern school-science diction that breaks historical story voice.

    The scanner is intentionally small and advisory. Technical detail is allowed
    in teen historical fiction; these patterns catch phrases that made recent
    pages sound like a classroom explanation instead of period-observable craft.
    """
    issues: list[str] = []
    lower = text.lower()
    seen: set[str] = set()
    for pattern, label in _MODERN_VOICE_PATTERNS:
        if re.search(pattern, lower, flags=re.IGNORECASE) and label not in seen:
            seen.add(label)
            issues.append(
                f"Modern voice phrase: '{label}' sounds like school-science diction; "
                "replace with period-observable sensory/craft language"
            )
    return issues[:8]


def find_explanation_density_issues(
    text: str,
    *,
    page_number: int | None = None,
) -> list[str]:
    """Find places where craft detail starts reading like a lesson.

    Teen historical fiction can and should contain technique. This check only
    flags clusters where material terms and causal explanation stack up so often
    that the scene risks becoming a classroom paragraph.
    """
    sentences = _split_sentences(text)
    if not sentences:
        return []

    lower_sentences = [sentence.lower() for sentence in sentences]
    explanatory_sentences: list[str] = []
    term_counts: Counter[str] = Counter()
    for sentence in lower_sentences:
        terms = [
            term
            for term in _EXPLANATION_MATERIAL_TERMS
            if re.search(rf"\b{re.escape(term)}s?\b", sentence)
        ]
        if terms:
            term_counts.update(terms)
        has_connector = any(
            connector in sentence for connector in _EXPLANATION_CONNECTORS
        )
        if terms and has_connector and len(sentence.split()) >= 9:
            explanatory_sentences.append(sentence)

    repeated_terms = [
        f"{term}={count}"
        for term, count in term_counts.most_common(4)
        if count >= (5 if page_number is None else 3)
    ]
    threshold = 4 if page_number is not None else max(10, len(sentences) // 8)
    issues: list[str] = []
    if len(explanatory_sentences) >= threshold:
        scope = f"Page {page_number}" if page_number is not None else "Story"
        issues.append(
            f"Explanation density: {scope} has {len(explanatory_sentences)} craft-explanation "
            "sentences; dramatize the rule through action, mistake, consequence, or dialogue"
        )
    if len(repeated_terms) >= 2 and len(explanatory_sentences) >= max(3, threshold - 2):
        scope = f"Page {page_number}" if page_number is not None else "Story"
        issues.append(
            f"Explanation density: {scope} leans repeatedly on material terms "
            f"({', '.join(repeated_terms)}); keep the clearest proof and trust the reader"
        )
    return issues[:4]


def find_teen_clarity_issues(text: str) -> list[str]:
    """Find wording that is grammatically valid but awkward for teen readers."""
    issues: list[str] = []
    lower = text.lower()
    seen: set[str] = set()
    for pattern, label in _TEEN_CLARITY_PATTERNS:
        if re.search(pattern, lower, flags=re.IGNORECASE) and label not in seen:
            seen.add(label)
            issues.append(
                f"Teen clarity: phrase '{label}' may sound abstract or school-like; "
                "replace with plain story speech or a concrete image"
            )

    technical_terms = set(_EXPLANATION_MATERIAL_TERMS) | {
        "angle",
        "measure",
        "pressure",
        "ratio",
        "system",
        "weight",
    }
    for sentence in _split_sentences(text):
        words = sentence.split()
        if len(words) < 48:
            continue
        lower_sentence = sentence.lower()
        term_hits = [
            term
            for term in technical_terms
            if re.search(rf"\b{re.escape(term)}s?\b", lower_sentence)
        ]
        if len(term_hits) >= 3:
            issues.append(
                "Teen clarity: long technical sentence may be hard to read; "
                "split it and turn at least one explanation into action or dialogue"
            )
            break
    return issues[:6]


def find_ai_prose_issues(
    text: str,
    *,
    repeated_phrase_min: int = 3,
) -> dict[str, list[str]]:
    """Find prose tells that make a story feel machine-written.

    ``hard`` means the issue should trigger one humanizing pass. It does not
    mean the story should hard-fail validation; the pass exists to fix voice
    before final QA. ``advisory`` means the issue is visible enough to report
    but not worth a rewrite by itself.
    """
    lower = text.lower()
    hard: list[str] = []
    advisory: list[str] = []
    seen_hard: set[str] = set()
    seen_advisory: set[str] = set()

    def add_hard(issue: str) -> None:
        if issue not in seen_hard:
            seen_hard.add(issue)
            hard.append(issue)

    def add_advisory(issue: str) -> None:
        if issue not in seen_advisory and issue not in seen_hard:
            seen_advisory.add(issue)
            advisory.append(issue)

    for pattern, label in _AI_CLICHE_PATTERNS:
        if re.search(pattern, lower, flags=re.IGNORECASE):
            add_hard(f"AI cliche phrase: '{label}'")

    for pattern, label in _FORMAL_CONNECTOR_PATTERNS:
        if re.search(pattern, lower, flags=re.IGNORECASE):
            add_hard(f"Over-formal AI connector: '{label}'")

    for pattern, label in _ABSTRACT_CLOSER_PATTERNS:
        if re.search(pattern, lower, flags=re.IGNORECASE):
            add_hard(f"Abstract AI-style closer: '{label}'")

    for pattern, label in _STOCK_IDIOM_PATTERNS:
        count = len(re.findall(pattern, lower, flags=re.IGNORECASE))
        if count >= 2:
            add_hard(f"Repeated stock body reaction: '{label}' appears {count} times")
        elif count == 1:
            add_advisory(f"Stock body reaction: '{label}'")

    for issue in find_modern_voice_issues(text):
        add_hard(issue)

    for issue in find_dialogue_tag_tics(text):
        add_hard(issue)

    for issue in find_awkward_generated_diction(text):
        add_hard(issue)

    for issue in find_echoed_image_motifs(text):
        add_hard(issue)

    for phrase, count in find_repeated_phrases(
        text,
        min_count=repeated_phrase_min,
    ).items():
        add_hard(f"Repeated anchor phrase appears {count} times: '{phrase}'")

    return {"hard": hard[:16], "advisory": advisory[:12]}


def fingerprint_for(role: str, conflict_engine: str, resolution_mode: str) -> str:
    """Build a normalized dedup key from a story's role/conflict/resolution axes."""

    def _norm(v: str) -> str:
        return re.sub(r"\s+", " ", (v or "").strip().lower())

    return f"{_norm(role)}|{_norm(conflict_engine)}|{_norm(resolution_mode)}"


def story_engine_from_memory(memory: dict[str, Any]) -> dict[str, str]:
    """Normalize story-engine fields from either outline bible or saved memory."""
    if not isinstance(memory, dict):
        return {}
    engine = memory.get("story_engine")
    source = engine if isinstance(engine, dict) else memory
    return {
        "social_world": _compact(
            source.get("social_world") or source.get("main_setting")
        ),
        "conflict_engine": _compact(
            source.get("conflict_engine") or source.get("conflict_type")
        ),
        "resolution_mode": _compact(
            source.get("resolution_mode") or source.get("climax_mechanism")
        ),
        "authority_mode": _compact(
            source.get("authority_mode") or source.get("antagonist_type")
        ),
        "similarity_risk": _compact(
            source.get("similarity_risk") or source.get("plot_summary")
        ),
    }


def find_repeated_story_engine(
    story_engine: dict[str, Any],
    previous_memories: list[dict[str, Any]] | None,
) -> list[str]:
    """Detect repeated plot machinery across stories without using empire rules."""
    current = story_engine_from_memory({"story_engine": story_engine})
    if not current or not previous_memories:
        return []

    current_text = " ".join(current.values())
    current_public_proof = any(
        marker in current_text for marker in _PUBLIC_PROOF_MARKERS
    )
    issues: list[str] = []

    for index, memory in enumerate(previous_memories, start=1):
        previous = story_engine_from_memory(memory)
        if not previous:
            continue
        shared_axes = [
            axis
            for axis in (
                "social_world",
                "conflict_engine",
                "resolution_mode",
                "authority_mode",
            )
            if current.get(axis)
            and previous.get(axis)
            and (
                current[axis] == previous[axis]
                or current[axis] in previous[axis]
                or previous[axis] in current[axis]
            )
        ]
        previous_text = " ".join(previous.values())
        previous_public_proof = any(
            marker in previous_text for marker in _PUBLIC_PROOF_MARKERS
        )

        if current_public_proof and previous_public_proof:
            issues.append(
                f"story_engine repeats public proof/court demonstration shape from previous story #{index}; "
                "choose a different resolution mode"
            )
            continue
        if len(shared_axes) >= 3:
            issues.append(
                f"story_engine repeats {', '.join(shared_axes)} from previous story #{index}; "
                "choose a different social world, conflict, or resolution"
            )

    return issues[:3]
