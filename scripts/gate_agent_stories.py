#!/usr/bin/env python3
"""Quality-gate agent-authored empire stories before Firestore publish.

Usage:
  backend/.venv/bin/python scripts/gate_agent_stories.py --empire pallava-empire
  backend/.venv/bin/python scripts/gate_agent_stories.py --empire pallava-empire --expect 10

Enforces length/anachronism checks plus Maratha-grade hygiene from the
agent-story-author skill: meta hooks, paragraph loops, soft AI labels,
immersion lectures, cross-file shared sentences, INDEX name uniqueness.

Does NOT call any model.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.pipeline.story_quality import (  # noqa: E402
    WEAK_OPENING_PHRASES,
    anachronism_replacements,
    find_banned_phrases,
)

MIN_PAGES = 6
MAX_PAGES = 10
# Wide on purpose: this catches broken or truncated pages. A tighter floor made writers
# pad finished stories, so length is judged by reading, not by this gate.
MIN_WORDS = 200
MAX_WORDS = 850
TARGET_AGE = 12

META_HOOK_RE = re.compile(
    r"\bhook of (?:morning|evening|night|dawn|day)\b|"
    r"^\s*beat\s*:|"
    r"\bpage goal\s*:|"
    r"\bmust_include\s*:|"
    r"\bemotional_tone\s*:",
    re.IGNORECASE | re.MULTILINE,
)

IMMERSION_BREAK_RE = re.compile(
    r"\blater centuries\b|"
    r"\blater kings\b|"
    r"\bof later (?:kings|centuries|ages|dynasties)\b|"
    r"\bnot tall gateway\b|"
    r"\bchemical words of later\b|"
    r"\btall (?:gopuram|gateway towers) of later\b",
    re.IGNORECASE,
)

SOFT_AI_LABELS = [
    "focused calm",
    "soft pride",
    "taut bravery",
    "fierce relief",
    "trembling courage",
    "quiet joy",
    "tired pride",
    "clear-eyed pride",
    "settled pride",
    "pepper ghost",
    "lesson, not trophy",
    "lesson not trophy",
    "wake true, weight true",
    "wake true",
]

EMPIRE_META: dict[str, dict[str, object]] = {
    "pallava-empire": {
        "name": "Pallava Empire",
        "region": "Tamil Nadu, Andhra Pradesh",
        "time_period": "275 – 897 CE",
        "tags": ["shore-temple", "mahabalipuram", "trade", "rock-cut"],
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bgopuram\b",
            r"\bgopura\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\brailway\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "gupta-empire": {
        "name": "Gupta Empire",
        "region": "Northern and Central India; Pataliputra",
        "time_period": "320 – 550 CE",
        "tags": ["golden-age", "science", "art", "iron-pillar"],
        "target_age": 14,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\btomato\b",
            r"\btea\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bquill\b",
            r"\bgopuram\b",
            r"\bgopura\b",
            r"\bnataraja\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\brailway\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "maurya-empire": {
        "name": "Maurya Empire",
        "region": "Indian subcontinent; Magadha / Pataliputra",
        "time_period": "322 – 185 BCE",
        "tags": ["ashoka", "edicts", "pataliputra", "buddhism", "arthashastra"],
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\btomato\b",
            r"\btea\b",
            r"\bgopuram\b",
            r"\bgopura\b",
            r"\bnataraja\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\brailway\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
            r"\bpaper\b",
            r"\bquill\b",
        ],
    },
    "chera-dynasty": {
        "name": "Chera Dynasty",
        "region": "Malabar coast and the Western Ghats; Muziris, Kodumanal",
        "time_period": "300 BCE – 1100 CE",
        "tags": ["muziris", "pepper", "roman-trade", "tamil"],
        "target_age": 14,
        # Like Pandya, this pack predates the agent pipeline and uses a long
        # page (median 1000 words). Holding new stories to the 620-820 default
        # would make them read as stunted beside their shelf-mates.
        "min_words": 780,
        "max_words": 1200,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\btomato\b",
            r"\btea\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bquill\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\bcannon\b",
            r"\brailway\b",
            r"\bspectacles\b",
            r"\bgopuram\b",
            r"\bgopura\b",
            r"\bnataraja\b",
            # Tamil stone building is corbelled and pillar-borne; the Roman
            # traders at Muziris did not leave arcuated architecture inland.
            r"\bvaulted\b",
            r"\bvault\b",
            r"\bdome\b",
            r"\barchway\b",
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "pandya-dynasty": {
        "name": "Pandya Dynasty",
        "region": "South India; Madurai, Korkai and the pearl coast",
        "time_period": "600 – 1300 CE",
        "tags": ["madurai", "pearl", "tamil", "sangam"],
        "target_age": 14,
        # This pack was written with a longer page than the agent-authored
        # packs (median 930 words), so new stories are held to the surviving
        # pack's own shape rather than the 620-820 default, which would make
        # them read as stunted next to their shelf-mates.
        "min_words": 760,
        "max_words": 1180,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\btomato\b",
            r"\btea\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bquill\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\bcannon\b",
            r"\brailway\b",
            r"\bspectacles\b",
            # The great Madurai gopurams are Nayak-period, centuries later;
            # the Nataraja bronze is a Chola devotional object.
            r"\bgopuram\b",
            r"\bgopura\b",
            r"\bnataraja\b",
            # Tamil stone building is corbelled and pillar-borne.
            r"\bvaulted\b",
            r"\bvault\b",
            r"\bdome\b",
            r"\barchway\b",
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "chola-empire": {
        "name": "Chola Empire",
        "region": "South India, Sri Lanka, Southeast Asia; Thanjavur",
        "time_period": "850 – 1279 CE",
        "tags": ["maritime", "bronze", "kaveri", "tamil"],
        "target_age": 14,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\btomato\b",
            r"\btea\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bquill\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\bcannon\b",
            r"\brailway\b",
            r"\bhorseshoe\b",
            r"\bspectacles\b",
            # Gopuram gateways and the Nataraja bronze postdate or are named
            # devotional objects; vimana towers are the Chola-period form.
            r"\bgopuram\b",
            r"\bgopura\b",
            r"\bnataraja\b",
            # Tamil ships are plank-built with corbelled stone ashore — the true
            # arch, vault and dome are not in this repertoire.
            r"\bvaulted\b",
            r"\bvault\b",
            r"\bdome\b",
            r"\barchway\b",
            # Speech register is Tamil and rank-specific.
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "rashtrakuta-empire": {
        "name": "Rashtrakuta Empire",
        "region": "Deccan Plateau; Manyakheta",
        "time_period": "753 – 982 CE",
        "tags": ["ellora", "rock-cut", "jain", "deccan"],
        "target_age": 14,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\btomato\b",
            r"\btea\b",
            r"\bcoffee\b",
            r"\bquill\b",
            r"\bgopuram\b",
            r"\bgopura\b",
            r"\bnataraja\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\bmusket\b",
            r"\bcannon\b",
            r"\brailway\b",
            r"\bhorseshoe\b",
            r"\bspectacles\b",
            # Deccan rock-cut halls are corbelled and pillar-borne; the true
            # arch, vault, and dome arrive in India centuries later.
            r"\bvaulted\b",
            r"\bvault\b",
            r"\bdome\b",
            r"\barchway\b",
            # Speech register is Kannada/Sanskrit and rank-specific.
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "mughal-empire": {
        "name": "Mughal Empire",
        "region": "North India, Deccan; Agra, Delhi, Lahore, Fatehpur Sikri",
        "time_period": "1556 – 1658 CE",
        "tags": ["taj-mahal", "akbar", "miniature", "architecture"],
        "target_age": 14,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\bpotatoes\b",
            r"\btomato\b",
            r"\btomatoes\b",
            r"\btea\b",
            r"\bcoffee\b",
            r"\bpalm-leaf\b",
            r"\bpalm leaf\b",
            r"\bquill\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\brailway\b",
            r"\bAllah hafiz\b",
            r"\bCaptain\b",
            r"\bAurangzeb\b",
            r"\bAlamgir\b",
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "ahom-kingdom": {
        "name": "Ahom Kingdom",
        "region": "Assam, Brahmaputra Valley; Garhgaon, Rangpur, Charaideo, Saraighat",
        "time_period": "1228 – 1826 CE",
        "tags": ["assam", "lachit-borphukan", "river-navy", "buranji", "muga-silk"],
        "target_age": 14,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\bpotatoes\b",
            r"\btomato\b",
            r"\btomatoes\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bquill\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\brailway\b",
            r"\bCaptain\b",
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "rajput-mewar": {
        "name": "Rajput Kingdoms (Mewar)",
        "region": "Rajasthan, Aravalli Hills; Chittorgarh, Kumbhalgarh, Udaipur, Gogunda",
        "time_period": "734 – 1615 CE",
        "tags": ["chittor", "rana-pratap", "honour", "miniature"],
        "target_age": 14,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\bpotatoes\b",
            r"\btomato\b",
            r"\btomatoes\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bquill\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\brailway\b",
            r"\bCaptain\b",
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "satavahana-empire": {
        "name": "Satavahana Empire",
        "region": "Deccan; Pratishthana, Govardhana, Kalyana, Dhanyakataka",
        "time_period": "230 BCE – 220 CE",
        "tags": ["deccan", "rock-cut-caves", "guilds", "yavana-trade"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es|s)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\btobacco\b",
            r"\bgroundnuts?\b",
            r"\bpeanuts?\b",
            r"\bcashews?\b",
            r"\bguavas?\b",
            r"\bpapayas?\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bbooks?\b",
            r"\bpalm[- ]leaf\b",
            r"\bbirch\b",
            r"\bquill\b",
            r"\bink\b",
            # No temples, images or the word Hindu in this period's ordinary life.
            r"\btemples?\b",
            r"\bidols?\b",
            r"\bHindu\b",
            r"\bstatues?\b",
            # The westerners are Yavanas; "Roman" is a modern label.
            r"\bRomans?\b",
            r"\bGreeks?\b",
            r"\bstirrups?\b",
            r"\bhorseshoes?\b",
            r"\bbazaar\b",
            r"\brupees?\b",
            r"\bsaree\b",
            r"\bsari\b",
            r"\bturbans?\b",
            r"\bbetel\b",
            r"\bareca\b",
            r"\btoddy\b",
            r"\bspinning wheel\b",
            r"\bmarble\b",
            r"\bcandles?\b",
            r"\bkites?\b",
            r"\bchess\b",
            r"\bminutes?\b",
            r"\bhours?\b",
            r"\bweeks?\b",
            r"\bo'clock\b",
            r"\bnamaste\b",
            r"\bNamo Buddhaya\b",
            r"\bCaptain\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
            # Later regional forms that do not belong in a Prakrit-speaking Deccan.
            r"\bayya\b",
            r"\bakka\b",
            r"\bgunpowder\b",
            r"\bcannon\b",
        ],
    },
    "mysore-kingdom": {
        "name": "Mysore Kingdom",
        "region": "Srirangapatna, Mysore, Bangalore, Channapatna; the Kaveri and the Western Ghats",
        "time_period": "1761 – 1799 CE",
        "tags": ["srirangapatna", "kaveri", "mysore", "karnataka"],
        "target_age": 13,
        "extra_forbidden": [
            r"\brailways?\b",
            r"\btelegraph\w*\b",
            r"\bphotograph\w*\b",
            r"\bbicycles?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bharmonium\b",
            r"\bkilomet\w+\b",
            r"\bo'clock\b",
            r"\bMysuru\b",
            r"\bBengaluru\b",
        ],
    },
    "delhi-sultanate": {
        "name": "Delhi Sultanate",
        "region": "Delhi: Siri, Tughlaqabad, Jahanpanah, Firozabad; the Yamuna and the Daulatabad road",
        "time_period": "1206 – 1526 CE",
        "tags": ["qutb-minar", "bazaar", "delhi", "stepwells"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es|s)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\btobacco\b",
            r"\bhookahs?\b",
            r"\bguavas?\b",
            r"\bpineapples?\b",
            r"\bpeanuts?\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpalm[- ]leaf\b",
            r"\bgopurams?\b",
            r"\brupees?\b",
            r"\bHindus?\b",
            r"\bIndia\w*\b",
            r"\bminutes?\b",
            r"\bo'clock\b",
            r"\bmiles?\b",
            r"\binch(?:es)?\b",
            r"\bkilomet\w+\b",
            r"\bCaptain\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
            r"\bmuskets?\b",
            r"\bmatchlocks?\b",
            r"\bpistols?\b",
            r"\bRed Fort\b",
            r"\bTaj\b",
            r"\bShahjahan\w*\b",
            r"\bMughals?\b",
        ],
    },
    "sikh-empire": {
        "name": "Sikh Empire",
        "region": "Punjab: Lahore, Amritsar, Multan, Peshawar; the Kashmir valley",
        "time_period": "1799 – 1849 CE",
        "tags": ["lahore", "amritsar", "punjab", "kashmir"],
        "target_age": 13,
        "extra_forbidden": [
            r"\brailways?\b",
            r"\btelegraph\w*\b",
            r"\bphotograph\w*\b",
            r"\bbicycles?\b",
            r"\bpetrol\b",
            r"\bharmonium\b",
            r"\bpalm[- ]leaf\b",
            r"\bPakistan\w*\b",
            r"\bKhalistan\w*\b",
            r"\bkilomet\w+\b",
            r"\bo'clock\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
    "hoysala-empire": {
        "name": "Hoysala Empire",
        "region": "Karnataka; Velapura (Belur), Dorasamudra (Halebidu), the Malnad hills",
        "time_period": "1026 – 1343 CE",
        "tags": ["karnataka", "soapstone-temples", "malnad", "tanks"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es|s)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\btobacco\b",
            r"\bgroundnuts?\b",
            r"\bpeanuts?\b",
            r"\bcashews?\b",
            r"\bguavas?\b",
            r"\bpapayas?\b",
            r"\bpineapples?\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bbooks?\b",
            r"\b(?:reed|quill|ink) ?pens?\b",
            # Period names are Dorasamudra and Velapura; the modern ones came after the fall.
            r"\bHalebid\w*\b",
            r"\bBelur\b",
            r"\bHassan\b",
            r"\bKarnataka\b",
            r"\bMysore\b",
            r"\bHindu\w*\b",
            r"\bLingayats?\b",
            r"\bgranite\b",
            r"\bbazaar\b",
            r"\brupees?\b",
            r"\bsaree\b",
            r"\bsari\b",
            r"\bnamaste\b",
            r"\bsahib\b",
            r"\bidlis?\b",
            r"\bdosas?\b",
            r"\bsambar\b",
            r"\bShivashiva\b",
            r"\bminutes?\b",
            r"\bhours?\b",
            r"\bo'clock\b",
            r"\bmiles?\b",
            r"\byards (?:away|off|long|wide|high|deep|from)\b",
            r"\binch(?:es)?\b",
            r"\bkilomet\w+\b",
            r"\bchairs?\b",
            r"\btables?\b",
            r"\bglass\b",
            r"\bclocks?\b",
            r"\bCaptain\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
            r"\bgunpowder\b",
            r"\bcannon\b",
            r"\bmatchlocks?\b",
        ],
    },
    "indus-valley": {
        "name": "Indus Valley Civilisation",
        "region": "Sindh, Punjab, Gujarat, Haryana, Rajasthan",
        "time_period": "c. 2600 – 1900 BCE",
        "tags": ["indus", "cities", "beads", "sea-trade"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\btobacco\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bsugar\b",
            r"\bpaper\b",
            r"\bquill\b",
            r"\biron\b",
            r"\bsteel\b",
            r"\bcoins?\b",
            r"\bhorses?\b",
            r"\bcamels?\b",
            r"\bgunpowder\b",
            r"\bspinning wheel\b",
            r"\bminutes?\b",
            r"\bhours?\b",
            r"\bo'clock\b",
            r"\bmiles?\b",
            r"\binch(?:es)?\b",
            r"\bnamaste\b",
            r"\bMohenjo-daro\b",
            r"\bHarappan?\b",
            r"\bDholavira\b",
            r"\bLothal\b",
            r"\bMeluhha\b",
            r"\bIndus\b",
        ],
    },
    "chalukya-empire": {
        "name": "Chalukya Empire",
        "region": "Deccan, Karnataka",
        "time_period": "c. 543 – 753 CE",
        "tags": ["chalukya", "badami", "temples", "deccan"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\bgroundnuts?\b",
            r"\btobacco\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bmarigolds?\b",
            r"\bcannons?\b",
            r"\bguns?\b",
            r"\bgunpowder\b",
            r"\bminutes?\b",
            r"\bo'clock\b",
            r"\bmiles?\b",
            r"\binch(?:es)?\b",
            r"\bnamaste\b",
            r"\bLad Khan\b",
            r"\bVirupaksha\b",
            r"\bMallikarjuna\b",
            r"\bKarnataka\b",
            r"\bVirupaksha\b",
        ],
    },
    "pala-empire": {
        "name": "Pala Empire",
        "region": "Bengal and Bihar",
        "time_period": "c. 750 – 1161 CE",
        "tags": ["pala", "bengal", "nalanda", "buddhism"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\bgroundnuts?\b",
            r"\btobacco\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bmarigolds?\b",
            r"\bcannons?\b",
            r"\bguns?\b",
            r"\bgunpowder\b",
            r"\bminutes?\b",
            r"\bo'clock\b",
            r"\bmiles?\b",
            r"\binch(?:es)?\b",
            r"\bnamaste\b",
            r"\bBangladesh\b",
            r"\bPaharpur\b",
            r"\bSumatra\b",
            r"\brupees?\b",
            r"\bspectacles\b",
            r"\bpapaya\b",
            r"\bpineapple\b",
            r"\bguava\b",
            r"\bcashews?\b",
        ],
    },
    "mahajanapadas": {
        "name": "Mahajanapadas",
        "region": "Sixteen lands of northern India",
        "time_period": "c. 600 – 345 BCE",
        "tags": ["mahajanapadas", "magadha", "vaishali", "buddhism"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\bgroundnuts?\b",
            r"\btobacco\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bmarigolds?\b",
            r"\bcannons?\b",
            r"\bguns?\b",
            r"\bgunpowder\b",
            r"\bminutes?\b",
            r"\bo'clock\b",
            r"\bmiles?\b",
            r"\binch(?:es)?\b",
            r"\bnamaste\b",
            r"\brupees?\b",
            r"\bletters?\b",
            r"\bwrite\b",
            r"\bwrote\b",
            r"\bwritten\b",
            r"\bgold coins?\b",
            r"\bstatue\b",
            r"\bPataliputra\b",
            r"\bAshoka\b",
            r"\bMaurya\b",
        ],
    },
    "amber-jaipur": {
        "name": "Kachhwahas of Amber and Jaipur",
        "region": "Amber and Jaipur, Rajasthan",
        "time_period": "c. 1100 – 1949 CE",
        "tags": ["amber", "jaipur", "kachhwaha", "rajasthan"],
        "target_age": 13,
        "extra_forbidden": [
            r"\btomato(?:es)?\b",
            r"\bpotato(?:es)?\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bmiles?\b",
            r"\binch(?:es)?\b",
            r"\bnamaste\b",
            r"\bcriminal\b",
            r"\btribes?\b",
            r"\brobbers?\b",
            r"\bmarauders?\b",
            r"\bqueen of the photograph\b",
            r"\bvyaghra\b",
        ],
    },
    "kushan-empire": {
        "name": "Kushan Empire",
        "region": "Bactria, Gandhara, Punjab, Mathura",
        "time_period": "c. 30 – 375 CE",
        "tags": ["gandhara", "mathura", "bactria", "coins"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchill?i(?:es)?\b",
            r"\bpotato(?:es)?\b",
            r"\btomato(?:es)?\b",
            r"\bmaize\b",
            r"\btobacco\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bquill\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\bcannon\b",
            r"\bstirrups?\b",
            r"\bspinning wheel\b",
            r"\bSilk Road\b",
            r"\bminutes?\b",
            r"\bhours?\b",
            r"\bo'clock\b",
            r"\bmiles?\b",
            r"\binch(?:es)?\b",
            r"\bnamaste\b",
            r"\bPeshawar\b",
            r"\bTaxila\b",
            r"\bBalkh\b",
            r"\bBegram\b",
        ],
    },
    "kakatiya-dynasty": {
        "name": "Kakatiya Dynasty",
        "region": "Telangana, Andhra Pradesh; Orugallu (Warangal), Motupalli",
        "time_period": "1163 – 1323 CE",
        "tags": ["warangal", "tank-irrigation", "rudrama-devi", "telugu"],
        "target_age": 13,
        "extra_forbidden": [
            r"\bchili\b",
            r"\bchilli\b",
            r"\bchillies\b",
            r"\bpotato\b",
            r"\bpotatoes\b",
            r"\btomato\b",
            r"\btomatoes\b",
            r"\bmaize\b",
            r"\btobacco\b",
            r"\bgroundnuts?\b",
            r"\bpeanuts?\b",
            r"\bcashews?\b",
            r"\bguavas?\b",
            r"\bpapayas?\b",
            r"\btea\b",
            r"\bchai\b",
            r"\bcoffee\b",
            r"\bpaper\b",
            r"\bquill\b",
            r"\bgunpowder\b",
            r"\bmusket\b",
            r"\bcannon\b",
            r"\bprinting press\b",
            r"\bphotograph\b",
            r"\brailway\b",
            # The city and the fort market are later; the period capital is Orugallu.
            r"\bHyderabad\b",
            r"\bGolconda\b",
            r"\bCaptain\b",
            r"\bnamaste\b",
            r"\bSir\b",
            r"\bMrs\b",
            r"\bMr\b",
        ],
    },
}


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def stories_dir(empire_id: str) -> Path:
    base = ROOT / "data" / "agent_stories"
    primary = base / empire_id
    if primary.is_dir():
        return primary
    for suffix in ("-empire", "-kingdom", "-dynasty", "-sultanate"):
        if empire_id.endswith(suffix):
            alt = base / empire_id[: -len(suffix)]
            if alt.is_dir():
                return alt
    return primary


def _paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n+", text) if len(p.strip()) >= 80]


def _dup_paragraph_issues(full: str) -> list[str]:
    counts = Counter(_paragraphs(full))
    issues = []
    for para, n in counts.items():
        if n >= 2:
            issues.append(f"duplicated paragraph x{n}: {para[:70]}…")
            if len(issues) >= 5:
                break
    return issues


def _dup_line_issues(full: str) -> list[str]:
    lines = [ln.strip() for ln in full.splitlines() if len(ln.strip()) >= 40]
    counts = Counter(lines)
    issues = []
    for line, n in counts.items():
        if n >= 3:
            issues.append(f"duplicated line x{n}: {line[:70]}…")
            if len(issues) >= 5:
                break
    return issues


def _soft_ai_issues(full: str) -> list[str]:
    low = full.lower()
    hits = [label for label in SOFT_AI_LABELS if label in low]
    # dedupe near-identical
    hits = sorted(set(hits))
    if len(hits) >= 2:
        return [f"soft AI labels ({len(hits)}): {', '.join(hits[:8])}"]
    if len(hits) == 1 and hits[0] in {
        "pepper ghost",
        "lesson, not trophy",
        "lesson not trophy",
        "wake true, weight true",
        "wake true",
    }:
        # even one formula slogan is enough to fail
        return [f"formula slogan: {hits[0]}"]
    return []


def _meta_issues(full: str) -> list[str]:
    if META_HOOK_RE.search(full):
        return ["meta scaffold/hook residue in prose (Hook of… / Beat: / etc.)"]
    return []


def _immersion_issues(full: str) -> list[str]:
    if IMMERSION_BREAK_RE.search(full):
        return ["immersion break: later-centuries/kings or gateway lecture"]
    return []


def _normalize_sentence(s: str) -> str:
    s = re.sub(r"\s+", " ", s.strip().lower())
    s = re.sub(r"[\"“”‘’]", "", s)
    return s


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for p in parts:
        n = _normalize_sentence(p)
        if len(n.split()) >= 12:
            out.append(n)
    return out


def load_index_names(directory: Path) -> tuple[list[str], list[str]]:
    """Return (protagonists, all_reserved_names) from INDEX.yaml if present."""
    index_path = directory / "INDEX.yaml"
    if not index_path.exists():
        return [], []
    text = index_path.read_text()
    try:
        stories = (yaml.safe_load(text) or {}).get("stories") or []
    except yaml.YAMLError as exc:
        print(f"WARNING: {index_path} is not valid YAML, so names are read line by line: {exc.problem}")
        stories = []
    if stories:
        protagonists = [str(s["protagonist"]) for s in stories if s.get("protagonist")]
        supporting = [str(n) for s in stories for n in s.get("supporting_names") or []]
        return protagonists, protagonists + supporting
    protagonists = re.findall(r"(?m)^\s*protagonist:\s*([A-Za-z][A-Za-z\-']*)\s*$", text)
    supporting: list[str] = []
    for match in re.finditer(r"(?m)^\s*supporting_names:\s*\[(.*?)\]\s*$", text):
        inner = match.group(1)
        supporting.extend(re.findall(r"[A-Za-z][A-Za-z\-']*", inner))
    reserved = protagonists + supporting
    return protagonists, reserved


def gate_story(path: Path, empire_id: str, allow_images: bool = False) -> dict:
    data = json.loads(path.read_text())
    issues: list[str] = []
    pages = data.get("pages") or []
    meta = EMPIRE_META.get(
        empire_id,
        {
            "name": empire_id,
            "region": "",
            "time_period": "",
            "tags": [],
            "extra_forbidden": [],
        },
    )

    if data.get("empire_id") != empire_id:
        issues.append(f"empire_id must be {empire_id}")
    if data.get("generation_status") not in {"published", "completed"}:
        issues.append("generation_status must be published or completed")
    if not data.get("title"):
        issues.append("missing title")
    if not data.get("summary") or len(str(data.get("summary"))) < 80:
        issues.append("summary too short (<80 chars)")
    expected_age = int(meta.get("target_age") or TARGET_AGE)
    # Packs written before the agent pipeline use a longer page; a pack may
    # pin its own band so new stories match the shelf they join.
    min_words = int(meta.get("min_words") or MIN_WORDS)
    max_words = int(meta.get("max_words") or MAX_WORDS)
    if int(data.get("target_age") or 0) != expected_age:
        issues.append(f"target_age should be {expected_age}")
    if not (MIN_PAGES <= len(pages) <= MAX_PAGES):
        issues.append(f"page count {len(pages)} outside {MIN_PAGES}-{MAX_PAGES}")

    empire = {
        "id": empire_id,
        "name": meta["name"],
        "region": meta["region"],
        "time_period": meta["time_period"],
        "tags": meta["tags"],
    }
    anach_res = anachronism_replacements(empire)
    full = "\n".join(p.get("content", "") for p in pages)
    opening = (pages[0].get("content", "")[:120].lower() if pages else "")
    for weak in WEAK_OPENING_PHRASES:
        if opening.startswith(weak) or f" {weak}" in opening[:80]:
            issues.append(f"weak opening phrase: {weak}")

    # The pipeline list also bans "remember that", which people say in letters and dialogue.
    banned = [hit for hit in find_banned_phrases(full) if hit.lower() != "remember that"]
    if banned:
        issues.append(f"banned AI phrases ({len(banned)}): {', '.join(banned[:8])}")

    for pattern, _repl in anach_res:
        if re.search(pattern, full, flags=re.IGNORECASE):
            issues.append(f"anachronism match: {pattern}")

    for pattern in meta.get("extra_forbidden") or []:
        assert isinstance(pattern, str)
        if pattern in {r"\bSir\b", r"\bMrs\b", r"\bMr\b"}:
            if re.search(pattern, full):
                issues.append(f"forbidden modern address: {pattern}")
        elif re.search(pattern, full, flags=re.IGNORECASE):
            issues.append(f"empire-forbidden term: {pattern}")

    issues.extend(_meta_issues(full))
    issues.extend(_dup_paragraph_issues(full))
    issues.extend(_dup_line_issues(full))
    issues.extend(_soft_ai_issues(full))
    issues.extend(_immersion_issues(full))

    page_words: list[int] = []
    for i, page in enumerate(pages, start=1):
        content = page.get("content") or ""
        wc = int(page.get("word_count") or 0) or _word_count(content)
        page_words.append(wc)
        if int(page.get("number") or 0) != i:
            issues.append(f"page number mismatch at index {i}")
        if not (min_words <= wc <= max_words):
            issues.append(f"page {i} words={wc} outside {min_words}-{max_words}")
        if not allow_images and (page.get("image_url") or page.get("image_prompt")):
            issues.append(f"page {i} has image fields (skip images for this run)")
        elif allow_images and page.get("image_url"):
            img_url = str(page.get("image_url"))
            if img_url.startswith("/"):
                disk_path = ROOT / "frontend" / "public" / img_url.lstrip("/")
                if not disk_path.is_file():
                    issues.append(f"page {i} missing local image file: {disk_path}")

    return {
        "file": path.name,
        "id": data.get("id"),
        "title": data.get("title"),
        "ok": not issues,
        "pages": len(pages),
        "page_words": page_words,
        "total_words": sum(page_words),
        "issues": issues,
        "sentences": _sentences(full),
    }


def batch_shared_sentence_issues(results: list[dict]) -> list[str]:
    owner: dict[str, str] = {}
    issues: list[str] = []
    for r in results:
        for sent in r.get("sentences") or []:
            prev = owner.get(sent)
            if prev and prev != r["file"]:
                issues.append(
                    f"shared sentence across {prev} and {r['file']}: {sent[:80]}…"
                )
                if len(issues) >= 12:
                    return issues
            else:
                owner[sent] = r["file"]
    return issues


def batch_index_name_issues(directory: Path) -> list[str]:
    protagonists, reserved = load_index_names(directory)
    issues: list[str] = []
    if not protagonists:
        return issues
    counts = Counter(protagonists)
    for name, n in counts.items():
        if n > 1:
            issues.append(f"INDEX duplicate protagonist: {name} x{n}")
    # supporting colliding with protagonists
    prot_set = set(protagonists)
    for name in reserved:
        if name in prot_set and reserved.count(name) > protagonists.count(name):
            # name appears as supporting elsewhere
            issues.append(f"INDEX name collision risk: {name} used as protagonist and supporting")
    for name in protagonists:
        # if name appears more than once in reserved beyond its protagonist slot
        if reserved.count(name) > 1:
            issues.append(f"INDEX reserved-name collision: {name}")
    # unique check already covered; also flag missing lasting_cost / ending_signature fields
    index_text = (directory / "INDEX.yaml").read_text()
    story_blocks = len(re.findall(r"(?m)^\s*-\s+file:", index_text))
    lasting = len(re.findall(r"(?m)^\s*lasting_cost:", index_text))
    endings = len(re.findall(r"(?m)^\s*ending_signature:", index_text))
    if story_blocks and lasting < story_blocks:
        issues.append(
            f"INDEX missing lasting_cost on some stories ({lasting}/{story_blocks})"
        )
    if story_blocks and endings < story_blocks:
        issues.append(
            f"INDEX missing ending_signature on some stories ({endings}/{story_blocks})"
        )
    return sorted(set(issues))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--empire", default="pallava-empire")
    parser.add_argument(
        "--expect",
        type=int,
        default=0,
        help="If >0, require at least this many story files to pass",
    )
    parser.add_argument(
        "--allow-images",
        action="store_true",
        help="Allow image_* fields on pages and verify local /images/... files exist",
    )
    args = parser.parse_args()

    directory = stories_dir(args.empire)
    if not directory.is_dir():
        print(f"Missing directory: {directory}")
        return 1

    files = sorted(
        p
        for p in directory.glob("*.json")
        if p.name not in {"QUALITY_REPORT.json", "IMAGE_PLAN.json"}
        and not p.name.startswith("_")
    )
    if not files:
        print(f"No story JSON files found in {directory}")
        return 1

    results = [gate_story(p, args.empire, allow_images=args.allow_images) for p in files]

    # batch issues attach to report (and fail the run)
    batch_issues = batch_shared_sentence_issues(results)
    batch_issues.extend(batch_index_name_issues(directory))
    if batch_issues:
        print("BATCH FAIL")
        for issue in batch_issues[:20]:
            print(f"  - {issue}")
        # mark all as failed for publish safety when batch contaminated
        for r in results:
            r["issues"] = list(r["issues"]) + ["batch contamination (see BATCH FAIL)"]
            r["ok"] = False

    # strip sentences from report payload
    for r in results:
        r.pop("sentences", None)

    passed = [r for r in results if r["ok"]]
    failed = [r for r in results if not r["ok"]]
    titles = [r["title"] for r in results]
    if len(titles) != len(set(titles)):
        print("FAIL duplicate titles")

    for r in results:
        status = "PASS" if r["ok"] else "FAIL"
        print(
            f"{status} {r['file']} | {r['title']} | pages={r['pages']} words={r['page_words']}"
        )
        for issue in r["issues"][:12]:
            print(f"  - {issue}")

    print(f"\nSummary: {len(passed)}/{len(results)} passed ({args.empire})")
    report_path = directory / "QUALITY_REPORT.json"
    report_path.write_text(
        json.dumps(
            {
                "empire_id": args.empire,
                "batch_issues": batch_issues,
                "passed": passed,
                "failed": failed,
            },
            indent=2,
        )
    )
    print(f"Wrote {report_path}")

    expect = args.expect or 0
    if failed or batch_issues:
        return 1
    if expect and len(passed) < expect:
        print(f"Expected >= {expect} passed stories, got {len(passed)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
