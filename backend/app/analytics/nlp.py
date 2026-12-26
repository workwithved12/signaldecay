"""Modular NLP intelligence pipeline (replaceable backend)."""

import re
from typing import Dict, Any, List


TOPIC_KEYWORDS = {
    "inflation": ["inflation", "cpi", "prices", "cost of living", "deflation"],
    "monetary_policy": ["interest rate", "central bank", "fed", "ecb", "rate hike", "rate cut", "monetary"],
    "fiscal_debt": ["debt", "deficit", "bond", "treasury", "sovereign", "fiscal", "default"],
    "labor": ["unemployment", "jobs", "payroll", "layoffs", "labor", "wages"],
    "growth": ["gdp", "recession", "growth", "output", "slowdown", "expansion"],
    "fx_trade": ["currency", "exchange rate", "tariff", "trade", "export", "import", "fx"],
}

NEGATIVE_WORDS = {
    "decline", "slump", "crisis", "risk", "surge", "shock", "default", "downgrade",
    "recession", "contraction", "inflation", "unemployment", "volatility", "selloff",
    "deficit", "weak", "stress", "threat", "uncertainty", "fall", "drop",
}

POSITIVE_WORDS = {
    "growth", "recovery", "expansion", "strong", "stabilize", "easing", "resilient",
    "surplus", "upgrade", "gain", "rebound", "cooling", "improvement", "rally",
}

KNOWN_ENTITIES = [
    "Federal Reserve", "ECB", "IMF", "World Bank", "Bank of Japan", "Bank of England",
    "US Treasury", "Eurozone", "G7", "G20", "OPEC", "RBI", "PBOC",
]


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text


def extract_entities(text: str) -> List[str]:
    found = []
    lower = text.lower()
    for ent in KNOWN_ENTITIES:
        if ent.lower() in lower:
            found.append(ent)
    return found


def classify_topic(text: str) -> str:
    lower = text.lower()
    best_topic = "macroeconomics"
    best_hits = 0
    for topic, kws in TOPIC_KEYWORDS.items():
        hits = sum(1 for kw in kws if kw in lower)
        if hits > best_hits:
            best_hits = hits
            best_topic = topic
    return best_topic


def analyze_tone(text: str) -> Dict[str, Any]:
    tokens = re.findall(r"[a-z]+", text.lower())
    if not tokens:
        return {"tone_score": 0.0, "tone_label": "neutral"}
    pos = sum(1 for t in tokens if t in POSITIVE_WORDS)
    neg = sum(1 for t in tokens if t in NEGATIVE_WORDS)
    total = pos + neg
    if total == 0:
        return {"tone_score": 0.0, "tone_label": "neutral"}
    score = (pos - neg) / total
    label = "positive" if score > 0.2 else "negative" if score < -0.2 else "neutral"
    return {"tone_score": round(float(score), 3), "tone_label": label}


def process_article(title: str, summary: str = "") -> Dict[str, Any]:
    combined = clean_text(f"{title} {summary}")
    tone = analyze_tone(combined)
    return {
        "cleaned_text": combined,
        "entities": extract_entities(combined),
        "topic": classify_topic(combined),
        "tone_score": tone["tone_score"],
        "tone_label": tone["tone_label"],
    }
