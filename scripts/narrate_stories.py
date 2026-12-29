"""Voice the live stories with Sarvam Bulbul v4 Pro. Run from the repo root.

    uv run --no-sync --with numpy --with pyyaml python scripts/narrate_stories.py fetch
    uv run --no-sync --with numpy --with pyyaml python scripts/narrate_stories.py prepare
    uv run --no-sync --with numpy --with pyyaml python scripts/narrate_stories.py voice --lang en [--story ID ...]

fetch    saves the text readers are served, so the captions match the voice
prepare  picks a voice for each story and writes the names in their own script
translate  writes the Tamil stories with DeepSeek on Sarvam, about a rupee each
tag      marks the sentences to act: sad, whisper, a laugh and so on
voice    makes one MP3 and one timing file per story
upload   copies finished narrations and Tamil texts to the story bucket

Every step can be stopped and started again: finished work is kept. The Tamil
scripts are in data/narration/ta/<story id>.json and can be corrected by hand.
"""

import argparse
import asyncio
import base64
import difflib
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import time
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np
import yaml
from dotenv import dotenv_values

ENV = {**dotenv_values(".env"), **os.environ}
WORK = Path(".review/narration")
LIVE = WORK / "live"
CLIPS = WORK / "clips"
OUT = WORK / "out"
DATA = Path("data/narration")
API = "https://api.sarvam.ai"

RATE = 24000
# Pro takes 500 characters a request, and refuses more than a few at once.
LIMIT = 460
IN_FLIGHT = 4
GROUP_GAP, PAGE_GAP, TITLE_GAP = 0.35, 0.9, 1.2

VOICES = {
    # One host reads every English story: the acted "stories" voices sounded fake.
    "en": dict.fromkeys(
        ("man", "old_man", "woman", "girl", "boy", "grave", "warm", "eerie"),
        "roopa_en_conversational",
    ),
    "ta": {
        "man": "gokul_ta_narration",
        "old_man": "gokul_ta_narration",
        "woman": "gokul_ta_narration",
        "girl": "gokul_ta_narration",
        "boy": "gokul_ta_narration",
        "grave": "vijay_ta_narration",
        "warm": "gokul_ta_narration",
        "eerie": "aravind_ta_suspense",
    },
}
TAMIL_EMPIRES = ("chola", "chera", "pandya", "pallava")


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_text(json.dumps(value, ensure_ascii=False, indent=1))
    part.replace(path)


def live_stories(only=None):
    stories = [read(p) for p in sorted(LIVE.glob("*.json"))]
    return [s for s in stories if not only or s["id"] in only]


# --- fetch -----------------------------------------------------------------


def fetch():
    sys.path.insert(0, "backend")
    from app.config import get_settings
    from app.services.firestore import LIVE_STORY_STATUSES, FirestoreService
    from app.models.story import Story

    count = 0
    # Straight from the database: the public API limits stories per visitor.
    for doc in FirestoreService(get_settings()).db.collection("stories").stream():
        story = Story.from_firestore(doc.id, doc.to_dict() or {})
        if story.generation_status not in LIVE_STORY_STATUSES:
            continue
        data = dict(
            id=story.id,
            empireId=story.empire_id,
            title=story.title,
            subtitle=story.subtitle,
            pages=[dict(content=p.content) for p in story.pages],
        )
        write(LIVE / f"{story.id}.json", data)
        count += 1
    print(count, "live stories saved")


# --- prepare ---------------------------------------------------------------


CAST_PROMPT = """Cast one reader for each of these audio stories. Every story has a teller note, a voice note
and its opening. Reply only with JSON {"<id>": "<role>", ...} for every id. Roles:
- warm: an expressive woman storyteller. The usual choice for a story told from outside ("he", "she").
- grave: a measured man. Told from outside, and mostly about war, power, death or loss.
- eerie: a low, dark man's voice. Only for a ghost story or real dread.
- man, old_man, woman, girl, boy: ONLY when a character tells the story as "I" or "we", or writes the
  letter. Match who that teller is and how old they are when telling it. An animal, object or group
  that tells its own story gets whichever of these suits its manner.
Do not choose old_man unless the teller really is old."""

NAMES_PROMPT = """These words come from English stories set in {empire}. A text-to-speech voice reads the
English aloud, and each Indian, Persian, Arabic, Turkic or other non-English name, place or word must
be said as the people of that place and time say it. For each such word give its correct spelling in
{script}: right vowel lengths, right dental or retroflex consonants, no letters added or lost. Keep an
English plural's s sound if the word has one. Invented names count too: spell them by their sound.
Give null for ordinary English words (also British spellings, compounds, noises, capitals) and for
European names. A line of the story follows each word to show how it is used.
Reply only with JSON {{"word": "spelling" or null, ...}}, with every word exactly as given."""

WORD = re.compile(r"[A-Za-zĀ-ɏḀ-ỿ]+(?:-[A-Za-zĀ-ɏḀ-ỿ]+)*")


def candidates(stories, english):
    """Words that look like names or Indian terms, most used first, each with a line."""
    count, line = Counter(), {}
    for story in stories:
        for text in [story["title"]] + [
            t
            for p in story["pages"]
            for t in re.split(r"(?<=[.!?])\s|\n+", p["content"])
        ]:
            for word in WORD.findall(text):
                count[word] += 1
                line.setdefault(word, text[:120])

    def known(w):
        stems = (w, w[:-1], w[:-2], w[:-2] + "e", w[:-3], w[:-3] + "e", w[:-3] + "y")
        return any(stem in english for stem in stems)

    out = {}
    for word, _ in count.most_common():
        low = word.lower()
        # A capitalised word also seen in small letters is just starting a sentence.
        if len(word) < 3 or (word != low and count[low]):
            continue
        if all(known(part) for part in low.split("-")) and word == low:
            continue
        if word != low and low in english and count[word] < 3:
            continue
        out[word] = line[word]
    return out


# Each letter as the class of sound it makes, so spellings can be compared.
SOUNDS = {
    "k": "कखगघகqxcg", "c": "चछजझசஜjz", "t": "टठडढतथदधடதd", "n": "नणङञமநனணஙஞंँम" + "m",
    "p": "पफबभபbfv" + "वவw", "r": "रऱர" + "ற", "l": "लळழளலऴ", "s": "शषसஷஸஶ",
}  # fmt: skip
CLASS = {letter: key for key, letters in SOUNDS.items() for letter in letters + key}


def skeleton(word):
    plain = unicodedata.normalize("NFD", word.lower())
    marks = {"\u0301": "", "\u0323": ""}
    plain = "".join(marks.get(c, c) for c in unicodedata.normalize("NFC", plain))
    for two, one in (("ksh", "ks"), ("zh", "l"), ("sh", "s"), ("ch", "c"), ("ph", "p")):
        plain = plain.replace(two, one)
    out = "".join(CLASS.get(c, "") for c in plain)
    return re.sub(r"(.)\1+", r"\1", out)


def sounds_alike(word, said):
    """False when a spelling has gained, lost or swapped a consonant."""
    a, b = skeleton(word), skeleton(said)
    # c, s, j and k share letters across these scripts, and nasals are often unwritten.
    fold = str.maketrans({"c": "s", "n": ""})
    a, b = (re.sub(r"(.)\1+", r"\1", x.translate(fold)) for x in (a, b))
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.75


async def prepare():
    sys.path.insert(0, "backend")
    from app.services.gemini_client import GeminiClient
    from google.genai import types

    gemini = GeminiClient()
    model, client = gemini.settings.gemini_text_model, gemini.client
    stories = live_stories()
    index = {}
    for path in Path("data/agent_stories").glob("*/INDEX.yaml"):
        for row in (yaml.safe_load(path.read_text()) or {}).get("stories", []):
            index[row["title"]] = row
    cast_path, names_path = DATA / "cast.json", DATA / "names.json"
    cast = read(cast_path) if cast_path.exists() else {}
    names = read(names_path) if names_path.exists() else {}
    english = set(Path("/usr/share/dict/words").read_text().split())
    gate, spent, odd = asyncio.Semaphore(10), 0.0, []

    async def ask(system, user):
        nonlocal spent
        config = types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            thinking_config=types.ThinkingConfig(thinking_level="LOW"),
        )
        for attempt in range(4):
            try:
                async with gate:
                    r = await asyncio.wait_for(
                        client.aio.models.generate_content(
                            model=model, contents=user, config=config
                        ),
                        120,
                    )
                use = r.usage_metadata
                out = (use.candidates_token_count or 0) + (
                    use.thoughts_token_count or 0
                )
                spent += use.prompt_token_count * 1.5e-6 + out * 9e-6
                return json.loads(r.text)
            except Exception:  # quota, network or a broken answer: try again
                if attempt == 3:
                    raise
                await asyncio.sleep(5 * (attempt + 1))

    async def choose(batch):
        briefs = {
            s["id"]: {
                **{
                    k: index.get(s["title"], {}).get(k)
                    for k in ("teller", "voice", "protagonist", "tone")
                },
                "opening": s["pages"][0]["content"][:500],
            }
            for s in batch
        }
        answer = await ask(CAST_PROMPT, json.dumps(briefs, ensure_ascii=False))
        cast.update(
            {i: r for i, r in answer.items() if i in briefs and r in VOICES["en"]}
        )
        write(cast_path, dict(sorted(cast.items())))

    async def spell(empire, words):
        tamil = any(t in empire for t in TAMIL_EMPIRES)
        answer = await ask(
            NAMES_PROMPT.format(
                empire=empire.replace("-", " "),
                script="Tamil script" if tamil else "Devanagari",
            ),
            json.dumps(words, ensure_ascii=False),
        )
        low, high = (0x0B80, 0x0BFF) if tamil else (0x0900, 0x097F)
        for word in words:
            said = answer.get(word)
            if not isinstance(said, str) or not said.strip():
                said = None
            elif not all(low <= ord(c) <= high or c in " -" for c in said) or (
                not sounds_alike(word, said)
            ):
                odd.append(f"{empire}: {word}={said}")
            names[empire][word] = said
        write(names_path, names)

    left = [s for s in stories if s["id"] not in cast]
    jobs = [choose(left[i : i + 15]) for i in range(0, len(left), 15)]
    for empire in sorted({s["empireId"] for s in stories}):
        known = names.setdefault(empire, {})
        found = candidates([s for s in stories if s["empireId"] == empire], english)
        words = [w for w in found if w not in known]
        jobs += [
            spell(empire, {w: found[w] for w in words[i : i + 50]})
            for i in range(0, len(words), 50)
        ]
    failed = [
        e
        for e in await asyncio.gather(*jobs, return_exceptions=True)
        if isinstance(e, Exception)
    ]
    print(f"{len(jobs)} asked, {len(failed)} failed, ${spent:.2f}", failed[:2])
    print("not cast", [s["title"] for s in stories if s["id"] not in cast])
    print("roles", Counter(cast.values()))
    print("names", sum(1 for e in names.values() for v in e.values() if v))
    print("check these by eye:", *odd, sep="\n  ")


# --- translate -------------------------------------------------------------

# Roughly: retell it as a story born in Tamil. Change no meaning; narration in plain
# written Tamil, speech as people speak; no Latin letters; same paragraph numbers.
TAMIL_AUTHOR = """நீங்கள் கல்கி, கி. ராஜநாராயணன் போன்றோரின் மரபில் வந்த ஒரு தமிழ்க் கதைசொல்லி. ஆங்கிலக் கதையைப் படித்து, அதைத் தமிழிலேயே பிறந்த கதை போலச் சொல்கிறீர்கள். இது மொழிபெயர்ப்பு அல்ல, மறுபடி சொல்லுதல்.

விதிகள்:
1. பொருள் மாறக்கூடாது. யார் என்ன செய்தார், யார் யாரிடம் சொன்னார், எத்தனை, எப்போது - எல்லாம் ஆங்கிலத்தில் உள்ளபடியே. எதையும் சேர்க்காதீர்கள், எதையும் விடாதீர்கள்.
2. கதை சொல்லும் பகுதி: எளிய எழுத்துத் தமிழ், கடந்த காலம், சிறிய வாக்கியங்கள்.
3. பேச்சு (மேற்கோளுக்குள்): உண்மையான பேச்சுத் தமிழ். "இருக்கிறது" அல்ல "இருக்கு"; "என்னால் முடியாது" அல்ல "என்னால முடியாது"; "நீங்கள் செய்கிறீர்கள்" அல்ல "நீங்க செய்றீங்க".
4. நண்பர்கள், சிறியவர்கள்: நீ, அவன், அவள். பெரியவர்கள், அறிமுகமில்லாதவர்கள்: நீங்க, அவர். ஒவ்வொருவரும் ஆணா பெண்ணா என்று முழுக் கதையிலிருந்து முதலில் முடிவு செய்து, கடைசி வரை மாற்றாதீர்கள்; தெரியாவிட்டால் டா, டி வேண்டாம்.
5. ஆங்கில மரபுத்தொடரின் சொற்களை அல்ல, அதன் பொருளைச் சொல்லுங்கள்.
6. ஆங்கில எழுத்துகளும் எண்களும் வேண்டாம். தலைப்பின் பொருளைத் தமிழில் எழுதுங்கள்; ஒலிபெயர்க்காதீர்கள்.
7. பெயர்களைக் கொடுத்துள்ளபடியே எழுதுங்கள்.
8. ஒவ்வொரு பத்தியையும் அதே எண்ணுடன் [1], [2] என்று, ஒவ்வொன்றாக எழுதுங்கள். வேறு எதுவும் எழுத வேண்டாம்."""
TAMIL_EXAMPLE = (
    """[1] "You're late," says the potter. "Have you eaten?"
[2] "I've had a cold since Tuesday," says Meena, "and you never even asked after me."
[3] He has gone red. He isn't a man who says sorry; he picks up the bigger pot, and carries it for her as far as the well.
[4] "Don't drop it," she says. "It cost me two days."\n""",
    """[1] "தாமதமா வந்திருக்கே," என்றார் குயவர். "சாப்பிட்டியா?"
[2] "செவ்வாய்க்கிழமையிலிருந்து எனக்குச் சளி பிடிச்சிருக்கு," என்றாள் மீனா. "எப்படி இருக்கேன்னு நீங்க ஒரு வார்த்தை கூடக் கேக்கலை."
[3] அவர் முகம் சிவந்துவிட்டது. மன்னிப்புக் கேட்கிற ஆள் இல்லை அவர். பேசாமல் பெரிய பானையைத் தூக்கிக்கொண்டு, கிணறு வரைக்கும் அவளுக்காகச் சுமந்து வந்தார்.
[4] "கீழே போட்டுடாதீங்க," என்றாள் அவள். "அதுக்கு எனக்கு ரெண்டு நாள் ஆச்சு."\n""",
)
TAMIL_NAMES = """Give the usual Tamil-script spelling of each name or word below, from stories set in
Indian history, as a careful Tamil newspaper or history book would print it. Words that are not
names (titles, foods, cloths, offices) are spelled by sound too. Tamil script only."""


# Spoken endings. Common in speech; in the narration they mean it has slipped.
SPOKEN = re.compile(
    r"(?:த்துல|ர்ல|ன்ல|ள்ல|ங்கள்ல|டுல|க்கிட்டு|க்கிட்டே|ிருக்கு|ிருச்சு|ஞ்சுது|ஞ்சு|ன்னு|னுச்சு|ுறான்|"
    r"ுறா|ுறாங்க|னாங்க|ட்டாங்க|ந்தாங்க|றாங்க|ஆச்சு|யிச்சு|வெச்சு|வெச்ச|மாட்டா|னா|ன்னா|டுச்சு|துச்சு)"
    r"(?![\u0b80-\u0bff])"
)
TAMIL_REMINDER = (
    "\n\n(கதை சொல்லும் பகுதி எழுத்துத் தமிழில் மட்டும்: வீசினாள், இருந்தது, தண்ணீரில். "
    "மேற்கோளுக்குள் உள்ள பேச்சு மட்டும் பேச்சுத் தமிழில்.)"
)


def spoken_narration(tamil):
    """Spoken-Tamil words found outside the quotation marks."""
    told = re.sub(r'["“][^"“”]*["”]|\*[^*]*\*', " ", "\n".join(tamil))
    return [
        w
        for w in re.findall(r"[\u0b80-\u0bff]+", told)
        if SPOKEN.search(w) and w not in ("ஆனா", "மூச்சு", "பேச்சு", "எனா", "நஞ்சு", "பஞ்சு")
    ]


def foreign(text):
    return {c for c in text if c.isalnum() and not "\u0b80" <= c <= "\u0bff"}


def tamil_paragraphs(reply, english):
    """The numbered paragraphs of a reply, and why they cannot be used, or None."""
    parts = re.split(r"^\[(\d+)\]\s*", reply or "", flags=re.M)
    tamil = [p.strip() for p in parts[2::2]]
    if parts[0].strip() or parts[1::2] != [str(i + 1) for i in range(len(english))]:
        return tamil, f"{len(tamil)} numbered paragraphs, not {len(english)}"
    for i, (want, text) in enumerate(zip(english, tamil), 1):
        if not text:
            return tamil, f"[{i}] is empty"
        if stray := foreign(text):
            return tamil, f"[{i}] has {''.join(sorted(stray))[:20]}"
        if len(want) > 60 and not 0.5 < len(text) / len(want) < 2.1:
            return tamil, f"[{i}] is {len(text) / len(want):.1f} times the English"
        words = text.split()
        if any(
            words[k : k + 5] == words[k + 5 : k + 10] for k in range(len(words) - 9)
        ):
            return tamil, f"[{i}] repeats itself"
    return tamil, None


async def translate(only):
    stories, known = live_stories(only), read(DATA / "names.json")
    spelled = read(DATA / "names_ta.json") if (DATA / "names_ta.json").exists() else {}
    failed, rupees, turn_at, slipped = [], 0.0, 0.0, 0
    # A few stories at a time, so finished ones arrive steadily.
    desk = asyncio.Semaphore(14)

    async def ask(client, messages, **more):
        nonlocal rupees, turn_at
        for attempt in range(20):
            # Sarvam's starter plan allows 50 requests a minute for these models.
            turn_at = max(turn_at + 60 / 45, time.monotonic())
            await asyncio.sleep(turn_at - time.monotonic())
            try:
                r = await client.post(
                    API + "/v2/chat/completions",
                    json=dict(
                        # Of the models Sarvam hosts, the one with the best Tamil.
                        model="deepseekv4.1-flash-1214",
                        messages=messages,
                        max_tokens=9000,
                        reasoning_effort="none",
                        **more,
                    ),
                )
            except httpx.TransportError:
                r = None
            if r is None or r.status_code in (429, 500, 502, 503, 504):
                await asyncio.sleep(min(30, 4 + 3 * attempt))
                continue
            if not r.is_success:
                raise RuntimeError(f"{r.status_code} {r.text[:300]}")
            use = r.json()["usage"]
            cached = (use.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
            rupees += (use["prompt_tokens"] - cached) * 14e-6 + cached * 0.25e-6
            rupees += use["completion_tokens"] * 55e-6
            return r.json()["choices"][0]["message"]["content"]
        raise RuntimeError("Still refused after 20 tries")

    async def mend(client, reply, english):
        """The reply with stray Russian or English words in it put into Tamil.

        Cheaper and surer than writing the whole page again, which may slip elsewhere.
        """
        tamil, problem = tamil_paragraphs(reply, english)
        if not problem or len(tamil) != len(english):
            return reply
        for i, text in enumerate(tamil):
            for _ in range(5):
                if not foreign(text):
                    break
                words = [w for w in re.split(r"\s+", text) if foreign(w)]
                note = (
                    f"English: {english[i]}\n\nTamil: {text}\n\nThe Tamil has words in a "
                    f"foreign script: {' '.join(words)}. Write the Tamil paragraph again with "
                    "the right Tamil word in place of each, in Tamil letters, and nothing "
                    "else changed. Reply with the paragraph only."
                )
                fixed = await ask(
                    client, [dict(role="user", content=note)], temperature=0.3
                )
                fixed = re.sub(r"^(Tamil:|\[\d+\])\s*", "", (fixed or "").strip())
                if fixed and "\n\n" not in fixed and 0.7 < len(fixed) / len(text) < 1.4:
                    text = fixed
            tamil[i] = text
        return "\n".join(f"[{i}] {t}" for i, t in enumerate(tamil, 1))

    async def spell(client, empire, words):
        """One Tamil spelling for each name, the same in every story of the empire."""
        want = [w for w in words if w not in spelled.setdefault(empire, {})]
        for w in [w for w in want if "\u0b80" <= known[empire][w][0] <= "\u0bff"]:
            spelled[empire][w] = known[empire][w]
            want.remove(w)
        for _ in range(4):
            if not want:
                return
            reply = await ask(
                client,
                [
                    dict(role="system", content=TAMIL_NAMES),
                    dict(
                        role="user",
                        content=f"Empire: {empire}\nReply with JSON, each word as a key:\n"
                        + json.dumps({w: "" for w in want}),
                    ),
                ],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            try:
                got = json.loads(reply)
            except ValueError:
                continue
            for w in list(want):
                t = str(got.get(w) or "").strip()
                if t and all("\u0b80" <= c <= "\u0bff" or c in " -" for c in t):
                    spelled[empire][w] = t
                    want.remove(w)

    async def one(client, story):
        nonlocal slipped
        path = DATA / "ta" / f"{story['id']}.json"
        if path.exists():
            return
        pages = [p["content"].split("\n\n") for p in story["pages"]]
        head = [story["title"], *filter(None, [story.get("subtitle")])]
        whole = "\n\n".join(["\n".join(head), *("\n\n".join(p) for p in pages)])
        names = spelled[story["empireId"]]
        found = sorted({w for w in WORD.findall(whole) if w in names})
        messages = [
            dict(
                role="system",
                content=f"{TAMIL_AUTHOR}\n\nபெயர்கள்: "
                + ", ".join(f"{w} = {names[w]}" for w in found)
                + f"\n\nமுழுக் கதை (பின்னணிக்கு மட்டும்):\n{whole}",
            ),
            dict(role="user", content=TAMIL_EXAMPLE[0].strip()),
            dict(role="assistant", content=TAMIL_EXAMPLE[1].strip()),
        ]
        done = []
        try:
            for k, page in enumerate(pages):
                english = head + page if k == 0 else page
                ask_page = "\n".join(f"[{i}] {q}" for i, q in enumerate(english, 1))
                problem = None
                for attempt in range(8):
                    again = f"\n\n(Last time: {problem}. Put that right.)"
                    text = ask_page + TAMIL_REMINDER + (again if problem else "")
                    turn = dict(role="user", content=text)
                    reply = await ask(client, [*messages, turn], temperature=0.6)
                    reply = await mend(client, reply, english)
                    tamil, problem = tamil_paragraphs(reply, english)
                    # Not worth losing a page over, so only the first tries insist on it.
                    slips = spoken_narration(tamil)
                    unquoted = [
                        i
                        for i, (want, text) in enumerate(zip(english, tamil), 1)
                        if ('"' in want) != any(q in text for q in '"“”')
                    ]
                    if not problem and attempt < 3:
                        if len(slips) > 2:
                            problem = "spoken Tamil in the narration: " + ", ".join(
                                slips[:6]
                            )
                        elif unquoted:
                            problem = f"speech marks missing or added in {unquoted}"
                    elif not problem:
                        slipped += len(slips) > 2
                    if not problem:
                        break
                else:
                    raise RuntimeError(f"page {k + 1}: {problem}")
                # The next page is written with this one in view. Kept exactly as it was
                # sent, because Sarvam bills a repeated beginning at a fiftieth.
                messages += [
                    dict(role="user", content=ask_page + TAMIL_REMINDER),
                    dict(role="assistant", content=reply),
                ]
                done.append(tamil)
        except Exception as error:  # keep going with the rest
            failed.append((story["id"], repr(error)[:200]))
            return
        top = [t.strip(" .*") for t in done[0][: len(head)]]
        done[0] = done[0][len(head) :]
        write(path, dict(title=top[0], subtitle=(top + [""])[1], pages=done))
        print(f"{story['title']} | {top[0]} [₹{rupees:.2f}]", flush=True)

    head = {"Authorization": f"Bearer {ENV['SARVAM_API_KEY']}"}
    limits = httpx.Limits(max_connections=20)
    async with httpx.AsyncClient(headers=head, timeout=150, limits=limits) as client:
        jobs = []
        for empire in {s["empireId"] for s in stories}:
            text = " ".join(
                f"{s['title']} {s.get('subtitle') or ''} "
                + " ".join(p["content"] for p in s["pages"])
                for s in stories
                if s["empireId"] == empire
            )
            words = sorted({w for w in WORD.findall(text) if known[empire].get(w)})
            jobs += [
                spell(client, empire, words[i : i + 60])
                for i in range(0, len(words), 60)
            ]
        await asyncio.gather(*jobs)
        write(DATA / "names_ta.json", spelled)
        print("names spelled", {e: len(v) for e, v in spelled.items()}, flush=True)

        async def seated(story):
            async with desk:
                await one(client, story)

        await asyncio.gather(*[seated(s) for s in stories])
    print(f"finished, ₹{rupees:.2f}, {slipped} pages in spoken Tamil", flush=True)
    print(len(failed), "failed", failed)


# --- proof -----------------------------------------------------------------

PROOF = """You are a senior Tamil editor proofreading a published Tamil translation of an English story for families.
You get the English page and the Tamil page, paragraph by paragraph. Find every real mistake:
- wrong meaning: a word misread, a wrong animal, fruit, tool, number, person or direction, an idiom translated
  word for word so that it means nothing in Tamil, "warm" turned into "burning hot", who does what mixed up
- English left in Tamil letters where a Tamil word or a translated nickname is needed
- grammar, spelling or sandhi mistakes, and any phrase no Tamil speaker would say
- something important left out, or something added
Use one word for one thing all through the story. Fixes already made on earlier pages may be listed.
Leave alone everything that is merely a matter of taste, the spoken Tamil in dialogue, the names, the style,
stammers, chants, noises and made-up words, and two ways of saying the same amount (a fortnight, fifteen days).
A fix must read as natural Tamil that a storyteller would say. If you are not sure it is better, leave it out.
Many paragraphs have no mistake. Check each sentence against the English before you decide.
Reply only with JSON: {"fixes": [{"p": paragraph number, "why": "few English words", "find": "the exact Tamil
words now there, copied letter for letter, long enough to be found once", "replace": "the corrected words"}]}
Give {"fixes": []} when the page is right."""

JUDGE = """A line of an English story has two Tamil versions, A and B, which differ in a few words. For each number choose
the one a careful Tamil editor would print: the right meaning of the English first, then natural, correct Tamil.
All the lines are from one story, in order. A person, animal or thing must have one name all through, so choose
the same way each time the same word is in question. Say = when neither is clearly better.
Reply only with JSON: {"1": "A", "2": "=", "3": "B", ...} with every number."""


def corrected(paragraph, find, replace):
    """The paragraph with one fix made, or None when the fix cannot be trusted."""
    if (
        not find
        or not replace
        or find == replace
        or paragraph.count(find) != 1
        or not 0.3 < len(replace) / len(find) < 3
        or re.search(r"[A-Za-z]", replace)
        or replace.count("*") != find.count("*")
        or replace.count('"') != find.count('"')
    ):
        return None
    return paragraph.replace(find, replace)


async def proof(only):
    """Read each Tamil page against the English once and mend what is wrong."""
    turn_at, made, refused, rupees, failed = 0.0, 0, 0, 0.0, []
    desk = asyncio.Semaphore(14)

    async def ask(client, body, system=PROOF):
        nonlocal turn_at, rupees
        problem = None
        for attempt in range(20):
            turn_at = max(turn_at + 60 / 47, time.monotonic())
            await asyncio.sleep(turn_at - time.monotonic())
            try:
                r = await client.post(
                    API + "/v2/chat/completions",
                    json=dict(
                        model="deepseekv4.1-flash-1214",
                        messages=[
                            dict(role="system", content=system),
                            dict(role="user", content=body),
                        ],
                        temperature=0.2,
                        max_tokens=16000,
                        # Finding slips is quick work; weighing them is worth some thought.
                        reasoning_effort="low" if system == JUDGE else "none",
                        response_format={"type": "json_object"},
                    ),
                )
            except httpx.TransportError as error:
                problem = repr(error)
                continue
            if not r.is_success:
                problem = f"{r.status_code} {r.text[:200]}"
                await asyncio.sleep(min(20, 2 + 2 * attempt))
                continue
            use = r.json()["usage"]
            rupees += use["prompt_tokens"] * 14e-6 + use["completion_tokens"] * 55e-6
            try:
                reply = json.loads(r.json()["choices"][0]["message"]["content"])
                if system == JUDGE:
                    return {int(n): str(v) for n, v in reply.items()}
                return [f for f in reply["fixes"] if isinstance(f, dict)]
            except (ValueError, KeyError, TypeError) as error:
                problem = repr(error)
        raise RuntimeError(problem)

    async def one(client, story):
        nonlocal made, refused
        path = DATA / "ta" / f"{story['id']}.json"
        log = DATA / "proof" / path.name
        if log.exists() or not path.exists():
            return
        title, subtitle, pages = story_text(story, "ta")
        pages = [list(p) for p in pages]
        english = [p["content"].split("\n\n") for p in story["pages"]]
        # The title and the line under it are read with the first page.
        english[0] = [story["title"], story.get("subtitle") or "-", *english[0]]
        pages[0] = [title, subtitle or "-", *pages[0]]
        done, trial = [], []
        try:
            for k, (was, now) in enumerate(zip(english, pages)):
                body = "\n\n".join(
                    f"[{i}] {a}\n[{i}] {b}" for i, (a, b) in enumerate(zip(was, now))
                )
                if done:
                    earlier = "\n".join(f"{f['find']} → {f['replace']}" for f in done)
                    body += f"\n\nFixes already made on earlier pages:\n{earlier}"
                for f in await ask(client, body):
                    i = f.get("p")
                    find, replace = str(f.get("find")), str(f.get("replace"))
                    if not isinstance(i, int) or not 0 <= i < len(now):
                        refused += 1
                        continue
                    text = corrected(now[i], find, replace)
                    if text is None:
                        refused += 1
                        continue
                    done.append(
                        dict(page=k, p=i, why=f.get("why"), find=find, replace=replace)
                    )
                    trial.append((was[i], now[i], text))
                    now[i] = text
            # Judged blind: a fix stays only if it beats the words it replaced.
            if done:
                lines = []
                for n, (line, old, text) in enumerate(trial, 1):
                    a, b = (old, text) if n % 2 else (text, old)
                    lines.append(f"{n}. {line}\nA: {a}\nB: {b}")
                verdict = await ask(client, "\n\n".join(lines), JUDGE)
                for n, f in reversed(list(enumerate(done, 1))):
                    f["kept"] = verdict.get(n) == ("B" if n % 2 else "A")
                    text = pages[f["page"]][f["p"]]
                    if not f["kept"] and text.count(f["replace"]) == 1:
                        pages[f["page"]][f["p"]] = text.replace(f["replace"], f["find"])
        except Exception as error:  # keep going with the rest
            failed.append((story["id"], repr(error)[:200]))
            return
        title, subtitle, *pages[0] = pages[0]
        write(path, dict(title=title, subtitle=subtitle.strip("-"), pages=pages))
        write(log, done)
        kept = sum(f["kept"] for f in done)
        made += kept
        refused += len(done) - kept
        print(f"{title}: {kept} of {len(done)} fixed [₹{rupees:.2f}]", flush=True)

    head = {"Authorization": f"Bearer {ENV['SARVAM_API_KEY']}"}
    async with httpx.AsyncClient(headers=head, timeout=240) as client:

        async def seated(story):
            async with desk:
                await one(client, story)

        await asyncio.gather(*[seated(s) for s in live_stories(only)])
    print(f"finished, ₹{rupees:.2f}, {made} fixes made, {refused} refused")
    print(len(failed), "failed", failed)


# --- tag -------------------------------------------------------------------

EMOTIONS = ("happy", "sad", "angry", "fear", "confused", "whisper", "shout")
SOUNDS = ("laugh", "sigh", "cry")
TAG = re.compile(r"</?[a-z]+>|\[[A-Z]+\] ?")
SENTENCE = re.compile(r"(?<=[.!?…][\"'”’])\s+|(?<=[.!?…])\s+")
DIRECTOR = """You direct a gifted narrator recording a story podcast for families. The sentences of the story
are numbered. Choose the ones the narrator should act, and how.
Feelings: happy (joy, delight, teasing), sad (grief, a goodbye, tenderness), angry, fear (dread,
suspense), confused (doubt, puzzlement), whisper (secrets, hush), shout (calling out, commands).
Sounds, made just before the sentence: laugh, sigh, cry.
- Mostly mark speech, and mark what the speaker feels underneath, not only the words. Mark
  narration only at the story's few strongest moments.
- fear is only for someone truly afraid. An ordinary question, even a tense one, is left plain.
- About one sentence in five. Plain telling in between is what makes the acted lines work.
- A sound is rare: at most one on a page, and only where the story itself has it.
- The last lines of a sad or quiet story are sad or left plain, never happy.
Reply with one line for each marked sentence, its number and one word, like: 14 fear"""


def sentences(paragraph):
    return [q for q in SENTENCE.split(paragraph) if q]


def tag_key(pages):
    return hashlib.sha256(json.dumps(pages, ensure_ascii=False).encode()).hexdigest()


def acted(paragraph, marks):
    """A paragraph with the tags Sarvam performs. `marks` is {sentence number: tag}."""
    out = []
    for i, q in enumerate(sentences(paragraph)):
        mark = marks.get(str(i))
        if mark in SOUNDS:
            q = f"[{mark.upper()}] {q}"
        elif mark:
            q = f"<{mark}>{q}</{mark}>"
        out.append(q)
    return " ".join(out)


def story_text(story, lang):
    """(title, subtitle, pages of paragraphs) in one language."""
    pages = [p["content"].split("\n\n") for p in story["pages"]]
    if lang == "en":
        return story["title"], story.get("subtitle") or "", pages
    script = read(DATA / lang / f"{story['id']}.json")
    if [len(p) for p in script["pages"]] != [len(p) for p in pages]:
        raise RuntimeError("Script paragraphs do not match the story")
    return script["title"], script["subtitle"], script["pages"]


async def tag(lang, only):
    failed, turn_at, count, total = [], 0.0, 0, 0
    desk = asyncio.Semaphore(12)

    async def one(client, story):
        nonlocal turn_at, count, total
        path = DATA / "tags" / lang / f"{story['id']}.json"
        pages = story_text(story, lang)[2]
        if path.exists() and read(path)["text"] == tag_key(pages):
            return
        places, lines = [], []
        for a, page in enumerate(pages):
            lines.append(f"\nPage {a + 1}")
            for b, paragraph in enumerate(page):
                for c, q in enumerate(sentences(paragraph)):
                    places.append(f"{a}.{b}.{c}")
                    lines.append(f"{len(places)} {q}")
        problem = None
        async with desk:
            for attempt in range(12):
                # Shares the starter plan's 50 requests a minute with translate.
                turn_at = max(turn_at + 60 / 54, time.monotonic())
                await asyncio.sleep(turn_at - time.monotonic())
                try:
                    r = await client.post(
                        API + "/v2/chat/completions",
                        json=dict(
                            model="deepseekv4.1-flash-1214",
                            messages=[
                                dict(role="system", content=DIRECTOR),
                                dict(role="user", content="\n".join(lines)),
                            ],
                            temperature=0.4,
                            max_tokens=3000,
                            reasoning_effort="none",
                        ),
                    )
                except httpx.TransportError as error:
                    problem = repr(error)
                    continue
                if not r.is_success:
                    problem = f"{r.status_code} {r.text[:200]}"
                    await asyncio.sleep(3 * attempt)
                    continue
                reply = r.json()["choices"][0]["message"]["content"] or ""
                marks = {
                    int(n): word.lower()
                    for n, word in re.findall(r"^\W*(\d+)\W+([A-Za-z]+)", reply, re.M)
                    if word.lower() in EMOTIONS + SOUNDS and 0 < int(n) <= len(places)
                }
                share = len(marks) / len(places)
                if 0.02 <= share <= 0.4:
                    write(
                        path,
                        dict(
                            text=tag_key(pages),
                            marks={places[n - 1]: w for n, w in sorted(marks.items())},
                        ),
                    )
                    count += len(marks)
                    total += len(places)
                    return
                problem = f"{share:.0%} of the sentences marked"
        failed.append((story["id"], problem))

    head = {"Authorization": f"Bearer {ENV['SARVAM_API_KEY']}"}
    async with httpx.AsyncClient(headers=head, timeout=100) as client:
        await asyncio.gather(*[one(client, s) for s in live_stories(only)])
    print(f"{count} of {total} sentences tagged, {len(failed)} failed", failed)


# --- voice -----------------------------------------------------------------

ONES = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen"
).split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def say_number(n):
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000:
        rest = " and " + say_number(n % 100) if n % 100 else ""
        return ONES[n // 100] + " hundred" + rest
    rest = " " + say_number(n % 1000) if n % 1000 else ""
    return say_number(n // 1000) + " thousand" + rest


def say_year(n):
    if n % 1000 < 10:
        return say_number(n)
    tail = n % 100
    if not tail:
        return say_number(n // 100) + " hundred"
    return f"{say_number(n // 100)} {'oh ' if tail < 10 else ''}{say_number(tail)}"


def spoken(text, lang, names):
    text = text.replace("*", "").replace("_", "")
    text = re.sub(r"\s*[—–]\s*", ", ", text)
    if lang == "en":
        text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
        text = re.sub(
            r"\b1\d{3}\b(?!\s*(?:rupees|men|horses|soldiers))",
            lambda m: say_year(int(m[0])),
            text,
        )
        text = re.sub(r"\b\d{1,6}\b", lambda m: say_number(int(m[0])), text)

        def native(word):
            # "Jagga-the-cook" has no spelling of its own, but its first part does.
            parts = [names.get(part) or part for part in word[0].split("-")]
            return names.get(word[0]) or "-".join(parts)

        text = WORD.sub(native, text)
    return text.strip()


def pieces(text):
    """A long paragraph cut between sentences, or between clauses if it must be."""
    if len(text) <= LIMIT:
        return [text]
    out = [""]
    for part in re.split(
        SENTENCE.pattern + r"|(?<=</[a-z]{3}>)\s+|(?<=</[a-z]{4}>)\s+|"
        r"(?<=</[a-z]{5}>)\s+|(?<=</[a-z]{7}>)\s+|(?<=</[a-z]{8}>)\s+",
        text,
    ):
        if len(part) > LIMIT:
            words, part = part.split(" "), ""
            for word in words:
                if len(part) + len(word) + 1 > LIMIT or (
                    len(part) > LIMIT * 0.7 and part.endswith((",", ";", ":"))
                ):
                    out.append(part)
                    part = ""
                part = (part + " " + word).strip()
        if len(out[-1]) + len(part) + 1 > LIMIT:
            out.append("")
        out[-1] = (out[-1] + " " + part).strip()
    return [p for p in out if p]


def groups(paragraphs):
    """Requests for one page: [(text, [paragraph numbers that begin in it])].

    Short turns of a conversation go together, so the voice hears the exchange.
    """
    out = []
    for i, para in enumerate(paragraphs):
        for j, piece in enumerate(pieces(para)):
            begins = [(i, 0)] if j == 0 else []
            if out and j == 0 and len(out[-1][0]) + len(piece) + 1 <= LIMIT:
                text, starts = out[-1]
                out[-1] = (text + "\n" + piece, starts + [(i, len(text) + 1)])
            else:
                out.append((piece, begins))
    return out


def begin_times(audio, text, offsets):
    """The second at which the paragraph at each of `offsets` begins in `audio`.

    Every sentence break is matched to a pause in one go, by how much speech lies
    between them. Matched one at a time, a break takes the pause a sentence too early.
    """
    offsets = [len(TAG.sub("", text[:o])) for o in offsets]
    text = TAG.sub("", text)
    step = RATE // 50
    frames = audio[: len(audio) // step * step].reshape(-1, step).astype(np.float32)
    level = np.sqrt((frames**2).mean(axis=1))
    quiet = level < max(60.0, np.percentile(level, 90) * 0.04)
    pauses, run, said = [], 0, 0  # (speech before it, its length, where speech resumes)
    for f, silent in enumerate(quiet):
        if silent:
            run += 1
            continue
        if run > 4 and said:
            pauses.append((said / 50, run / 50, f / 50))
        run = 0
        said += 1
    breaks = {m.end() for m in re.finditer(r"[.!?…][\"'”’]*\s+", text)} | set(offsets)
    breaks = sorted(b for b in breaks if 0 < b < len(text))
    rate = said / 50 / len(text)

    def misfit(chars, seconds):
        want = chars * rate
        return ((seconds - want) / (0.25 * want**0.5 + 0.15)) ** 2 / 2

    # Last pause used -> (cost, break matched to it, speech before it, matches so far)
    states = {-1: (0.0, 0, 0.0, ())}
    for b in breaks:
        after = {}
        for k, (cost, at, spoke, found) in states.items():
            if b not in offsets:  # the voice may run two sentences together
                after[k] = min(
                    after.get(k, (float("inf"),)), (cost + 0.9, at, spoke, found)
                )
            for j in range(k + 1, len(pauses)):
                before, length, resumes = pauses[j]
                if before - spoke > (b - at) * rate * 2 + 3:
                    break
                worth = cost + misfit(b - at, before - spoke) - 2 * min(length, 0.8)
                after[j] = min(
                    after.get(j, (float("inf"),)),
                    (worth, b, before, (*found, (b, resumes))),
                )
        states = after
    if not states:
        return [o / len(text) * len(audio) / RATE for o in offsets]
    best = min(
        states.values(),
        key=lambda s: s[0] + misfit(len(text) - s[1], said / 50 - s[2]),
    )
    times = dict(best[3])
    # A "* * *" divider has no words, so at the end of a clip it begins as the clip ends.
    return [times.get(o, len(audio) / RATE) for o in offsets]


class Voicer:
    def __init__(self, client, budget):
        self.client = client
        self.gate = asyncio.Semaphore(IN_FLIGHT)
        self.budget = budget
        self.sent = 0
        self.pace: dict[str, list[float]] = {}
        self.log = (WORK / "requests.jsonl").open("a")

    async def request(self, payload):
        async with self.gate:
            for attempt in range(40):
                if self.sent + len(payload["text"]) > self.budget:
                    raise RuntimeError("Character budget reached")
                try:
                    r = await self.client.post(API + "/text-to-speech", json=payload)
                except httpx.TransportError:
                    await asyncio.sleep(5)
                    continue
                if r.status_code in (429, 500, 502, 503, 504):
                    wait = r.headers.get("retry-after")
                    await asyncio.sleep(float(wait) if wait else min(20, 2 + attempt))
                    continue
                if not r.is_success:
                    raise RuntimeError(f"{r.status_code} {r.text[:300]}")
                break
            else:
                raise RuntimeError("Still refused after 40 tries")
        self.sent += len(payload["text"])
        body = r.json()
        raw = base64.b64decode(body["audios"][0])
        at = raw.find(b"data")
        if not raw.startswith(b"RIFF") or at < 0:
            raise RuntimeError("Expected WAV")
        return body, np.frombuffer(raw[at + 8 :][: len(raw[at + 8 :]) // 2 * 2], "<i2")

    async def clip(self, text, lang, speaker):
        payload = dict(
            model="bulbul:v4-pro",
            speaker=speaker,
            language_code=lang + "-IN",
            text=text,
            speech_sample_rate=RATE,
            output_audio_codec="wav",
        )
        name = hashlib.sha256(json.dumps(payload).encode()).hexdigest()
        path = CLIPS / lang / f"{name}.flac"
        if path.exists():
            return await asyncio.to_thread(decode, path)
        pace = self.pace.setdefault(speaker + lang, [])
        takes = []
        # A take far off the voice's usual speed has dropped or repeated words. Try it
        # again. A warning alone only means Sarvam could not check the take: those match
        # the text as well as the rest, and the warning comes back every time.
        for _ in range(3):
            body, audio = await self.request(payload)
            each = len(audio) / RATE / len(TAG.sub("", text))
            usual = statistics.median(pace) if len(pace) > 20 else each
            odd = len(text) > 80 and not 0.65 < each / usual < 1.6
            self.log.write(
                json.dumps(
                    dict(
                        id=body.get("request_id"),
                        clip=name,
                        chars=len(text),
                        seconds=round(len(audio) / RATE, 2),
                        warnings=body.get("warnings"),
                        odd=odd,
                    )
                )
                + "\n"
            )
            self.log.flush()
            takes.append((abs(each / usual - 1), audio))
            if not odd:
                pace.append(each)
                break
        audio = min(takes, key=lambda t: t[0])[1]
        await asyncio.to_thread(encode, audio, path, ["-c:a", "flac"])
        return audio

    async def story(self, story, lang, role, names):
        speaker = VOICES[lang][role]
        title, subtitle, pages = story_text(story, lang)
        tags = read(DATA / "tags" / lang / f"{story['id']}.json")
        if tags["text"] != tag_key(pages):
            raise RuntimeError("Tagged before the text changed: run the tag step again")
        say = lambda t: spoken(t, lang, names)  # noqa: E731
        opening = say(title).rstrip(".") + "."
        if subtitle:
            opening += "\n" + say(subtitle)

        def perform(a, b, paragraph):
            here = f"{a}.{b}."
            marks = {
                k[len(here) :]: v
                for k, v in tags["marks"].items()
                if k.startswith(here)
            }
            return say(acted(paragraph, marks))

        plan = [
            groups([perform(a, b, q) for b, q in enumerate(page)])
            for a, page in enumerate(pages)
        ]
        stamp = hashlib.sha256(
            json.dumps([speaker, opening, plan], ensure_ascii=False).encode()
        ).hexdigest()
        done = OUT / lang / f"{story['id']}.json"
        if done.exists() and read(done)["stamp"] == stamp:
            return "kept"
        texts = [opening] + [text for page in plan for text, _ in page]
        clips = await asyncio.gather(*[self.clip(t, lang, speaker) for t in texts])
        parts, clock, starts = [], 0.0, []

        def add(audio, gap):
            nonlocal clock
            parts.extend((audio, np.zeros(int(gap * RATE), "<i2")))
            clock += (len(audio) + int(gap * RATE)) / RATE

        rest = iter(clips)
        add(next(rest), TITLE_GAP)
        for page in plan:
            row = []
            for k, (text, begins) in enumerate(page):
                audio = next(rest)
                inside = [offset for _, offset in begins if offset]
                times = begin_times(audio, text, inside) if inside else []
                if len(inside) < len(begins):
                    times = [0.0, *times]
                row += [round(clock + t, 2) for t in times]
                add(audio, PAGE_GAP if k == len(page) - 1 else GROUP_GAP)
            starts.append(row)
        whole = np.concatenate(parts)
        # A new voicing gets a new name, so old timings never meet new sound.
        file = f"{story['id']}-{stamp[:10]}.mp3"
        await asyncio.to_thread(
            encode,
            whole,
            OUT / lang / file,
            # Podcast loudness, so no story is quieter than the next.
            ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(RATE), "-b:a", "56k"],
        )
        write(
            done,
            dict(
                duration=round(len(whole) / RATE, 2),
                starts=starts,
                file=file,
                pages=None if lang == "en" else pages,
                speaker=speaker,
                stamp=stamp,
            ),
        )
        return f"{clock / 60:.1f} min"


def encode(audio, path, options):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name("part-" + path.name)
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(RATE)]
        + ["-ac", "1", "-i", "-", *options, str(part)],
        input=audio.tobytes(),
        check=True,
    )
    part.replace(path)


def decode(path):
    raw = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "s16le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, "<i2")


async def voice(lang, only, budget):
    cast, names = read(DATA / "cast.json"), read(DATA / "names.json")
    todo = live_stories(only)
    if lang != "en":
        todo = [s for s in todo if (DATA / lang / f"{s['id']}.json").exists()]
    WORK.mkdir(parents=True, exist_ok=True)
    # Three stories at once keep the four requests busy without loading everything.
    turn = asyncio.Semaphore(3)
    began, done, failed = time.time(), 0, []
    headers = {"api-subscription-key": ENV["SARVAM_API_KEY"]}
    async with httpx.AsyncClient(headers=headers, timeout=120) as client:
        voicer = Voicer(client, budget)

        async def one(story):
            nonlocal done
            async with turn:
                try:
                    note = await voicer.story(
                        story, lang, cast[story["id"]], names.get(story["empireId"], {})
                    )
                except Exception as error:  # one bad story must not stop the rest
                    failed.append(story["id"])
                    note = f"FAILED {error!r}"
            done += 1
            print(
                f"{done}/{len(todo)} {story['title']}: {note} "
                f"[{voicer.sent} chars, {(time.time() - began) / 60:.0f} min]",
                flush=True,
            )

        await asyncio.gather(*[one(s) for s in todo])
    print("finished,", len(failed), "failed", failed)


def upload(lang, only):
    from google.cloud import storage

    bucket = storage.Client().bucket(ENV["GCS_BUCKET_NAME"])
    folder = OUT / lang
    there = {b.name: b.size for b in bucket.list_blobs(prefix=f"audio/{lang}/")}

    def send(path):
        sound = folder / read(path)["file"]
        name = f"audio/{lang}/{sound.name}"
        if there.get(name) != sound.stat().st_size:
            blob = bucket.blob(name)
            blob.cache_control = "private, max-age=604800"
            blob.upload_from_filename(sound, content_type="audio/mpeg", timeout=300)
        # Last, so a story is never announced before its sound is there.
        bucket.blob(f"audio/{lang}/{path.name}").upload_from_filename(
            path, content_type="application/json"
        )

    if lang != "en":
        upload_text(bucket, lang, only)
    paths = [p for p in sorted(folder.glob("*.json")) if not only or p.stem in only]
    with ThreadPoolExecutor(6) as pool:
        for count, _ in enumerate(pool.map(send, paths), 1):
            if count % 40 == 0 or count == len(paths):
                print(count, "of", len(paths), "stories uploaded", flush=True)


def upload_text(bucket, lang, only):
    """The words to read, and one list of every title for the shelves."""
    texts = {p.stem: read(p) for p in sorted((DATA / lang).glob("*.json"))}

    def send(name, content):
        bucket.blob(f"text/{lang}/{name}.json").upload_from_string(
            json.dumps(content, ensure_ascii=False), content_type="application/json"
        )

    wanted = [name for name in texts if not only or name in only]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda name: send(name, texts[name]), wanted))
    titles = {
        name: {"title": text["title"], "subtitle": text["subtitle"]}
        for name, text in texts.items()
    }
    send("index", titles)
    print(len(wanted), "texts uploaded", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "step",
        choices=["fetch", "prepare", "translate", "proof", "tag", "voice", "upload"],
    )
    parser.add_argument("--lang", choices=["en", "ta"], default="en")
    parser.add_argument("--story", nargs="*")
    parser.add_argument("--budget", type=int, default=7_500_000, help="characters")
    args = parser.parse_args()
    if args.step == "fetch":
        fetch()
    elif args.step == "prepare":
        asyncio.run(prepare())
    elif args.step == "translate":
        asyncio.run(translate(args.story))
    elif args.step == "proof":
        asyncio.run(proof(args.story))
    elif args.step == "tag":
        asyncio.run(tag(args.lang, args.story))
    elif args.step == "upload":
        upload(args.lang, args.story)
    else:
        asyncio.run(voice(args.lang, args.story, args.budget))
