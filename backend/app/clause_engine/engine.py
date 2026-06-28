"""Deterministic clause engine — works with ZERO Ollama dependency.

Given segmented clauses, it:
  * classifies each clause into a category (using the JSON pattern libraries)
  * assigns a baseline riskLevel + confidence
  * detects named risks (unlimited liability, one-sided termination, long notice,
    broad IP, non-compete, auto-renewal, hidden penalty, mandatory arbitration,
    foreign jurisdiction, unlimited indemnity, etc.)
  * extracts money amounts (₹/$/Rs/USD/INR + frequency words)
  * extracts deadlines (durations, notice/renewal/expiry/lock-in)

Everything here is regex/keyword based and fully offline.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

_PATTERNS_DIR = Path(__file__).resolve().parent / "patterns"


# --------------------------------------------------------------------------
# Pattern loading (compiled once at import)
# --------------------------------------------------------------------------
@dataclass
class _RiskRule:
    id: str
    title: str
    severity: str
    regex: list[re.Pattern]
    plainEnglish: str
    whyItMatters: str
    negotiationIdea: str


@dataclass
class _Pattern:
    id: str
    category: str
    keywords: list[str]
    regex: list[re.Pattern]
    baseRisk: str
    risks: list[_RiskRule]


def _compile(patterns: list[str]) -> list[re.Pattern]:
    out = []
    for p in patterns:
        try:
            out.append(re.compile(p, re.IGNORECASE))
        except re.error:
            continue
    return out


def _load_patterns() -> list[_Pattern]:
    pats: list[_Pattern] = []
    for fp in sorted(_PATTERNS_DIR.glob("*.json")):
        try:
            raw = json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            continue
        risks = []
        for r in raw.get("risks", []):
            risks.append(
                _RiskRule(
                    id=r.get("id", ""),
                    title=r.get("title", ""),
                    severity=r.get("severity", "review"),
                    regex=_compile(r.get("regex", [])),
                    plainEnglish=r.get("plainEnglish", ""),
                    whyItMatters=r.get("whyItMatters", ""),
                    negotiationIdea=r.get("negotiationIdea", ""),
                )
            )
        pats.append(
            _Pattern(
                id=raw.get("id", fp.stem),
                category=raw.get("category", "Miscellaneous"),
                keywords=[k.lower() for k in raw.get("keywords", [])],
                regex=_compile(raw.get("regex", [])),
                baseRisk=raw.get("baseRisk", "standard"),
                risks=risks,
            )
        )
    return pats


PATTERNS: list[_Pattern] = _load_patterns()

_RISK_ORDER = {"standard": 0, "review": 1, "attention": 2}


# --------------------------------------------------------------------------
# Money & deadline extraction
# --------------------------------------------------------------------------
_CURRENCY_MAP = {
    "₹": "INR",
    "rs.": "INR",
    "rs": "INR",
    "inr": "INR",
    "rupees": "INR",
    "$": "USD",
    "usd": "USD",
    "us$": "USD",
    "dollars": "USD",
    "€": "EUR",
    "eur": "EUR",
    "£": "GBP",
    "gbp": "GBP",
}

# Matches things like: ₹50,000 | Rs. 1,20,000 | $5,000.00 | USD 10000 | INR 25000
_MONEY_RE = re.compile(
    r"""(?P<pre>₹|\$|€|£|Rs\.?|USD|INR|EUR|GBP|US\$)\s?
        (?P<amt>\d[\d,]*(?:\.\d+)?)
        |
        (?P<amt2>\d[\d,]*(?:\.\d+)?)\s?
        (?P<post>rupees|dollars|INR|USD|EUR|GBP)
    """,
    re.VERBOSE | re.IGNORECASE,
)

_FREQUENCY_WORDS = [
    ("per annum", "per year"),
    ("per year", "per year"),
    ("annually", "per year"),
    ("yearly", "per year"),
    ("per month", "per month"),
    ("monthly", "per month"),
    ("p.m.", "per month"),
    ("per week", "per week"),
    ("weekly", "per week"),
    ("per day", "per day"),
    ("per hour", "per hour"),
    ("hourly", "per hour"),
    ("one-time", "one-time"),
    ("one time", "one-time"),
    ("lump sum", "one-time"),
    ("per milestone", "per milestone"),
    ("per invoice", "per invoice"),
]

# Money "type" hints by keyword in the surrounding clause.
_MONEY_TYPE_HINTS = [
    ("salary", "Salary"),
    ("ctc", "Salary"),
    ("wage", "Salary"),
    ("deposit", "Deposit"),
    ("rent", "Rent"),
    ("fee", "Fee"),
    ("penalty", "Penalty"),
    ("late", "Late Fee"),
    ("retainer", "Retainer"),
    ("advance", "Advance"),
    ("bonus", "Bonus"),
    ("refund", "Refund"),
]

# Durations like "30 days", "two (2) months", "fifteen (15) days", "3 years".
# Handles both plain numbers/words and the common legal form "fifteen (15) days"
# where a spelled-out number is followed by a parenthetical digit.
_NUMBER_WORDS = (
    "one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
    "fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|"
    "forty-five|sixty|ninety"
)
_UNIT = r"(day|days|week|weeks|month|months|year|years)"
_DURATION_RE = re.compile(
    r"\b(?:"
    r"(?:" + _NUMBER_WORDS + r")\s*(?:\(\s*\d{1,4}\s*\)\s*)?"   # word, opt (15)
    r"|\d{1,4}\s*"                                              # or a bare number
    r")" + _UNIT + r"\b",
    re.IGNORECASE,
)

_DEADLINE_TYPE_HINTS = [
    ("notice", "Notice Period"),
    ("renew", "Renewal"),
    ("expir", "Expiry"),
    ("term of", "Term"),
    ("lock-in", "Lock-in"),
    ("lock in", "Lock-in"),
    ("probation", "Probation"),
    ("cure", "Cure Period"),
    ("payment", "Payment Due"),
    ("due within", "Payment Due"),
    ("vacate", "Vacating"),
    ("warranty", "Warranty Period"),
    ("delivery", "Delivery"),
]


def _detect_frequency(window: str) -> str:
    low = window.lower()
    for needle, label in _FREQUENCY_WORDS:
        if needle in low:
            return label
    return ""


def _money_type(window: str) -> str:
    low = window.lower()
    for needle, label in _MONEY_TYPE_HINTS:
        if needle in low:
            return label
    return "Amount"


def extract_money(clause_text: str, clause_ref: str) -> list[dict]:
    out: list[dict] = []
    for m in _MONEY_RE.finditer(clause_text):
        pre = (m.group("pre") or m.group("post") or "").strip().lower()
        amt = m.group("amt") or m.group("amt2") or ""
        if not amt:
            continue
        currency = _CURRENCY_MAP.get(pre, _CURRENCY_MAP.get(pre.rstrip("."), "INR"))
        start = max(0, m.start() - 60)
        end = min(len(clause_text), m.end() + 60)
        window = clause_text[start:end]
        out.append(
            {
                "type": _money_type(window),
                "amount": amt,
                "currency": currency,
                "frequency": _detect_frequency(window),
                "clauseRef": clause_ref,
            }
        )
    return out


def extract_deadlines(clause_text: str, clause_ref: str) -> list[dict]:
    out: list[dict] = []
    low = clause_text.lower()
    for m in _DURATION_RE.finditer(clause_text):
        start = max(0, m.start() - 60)
        end = min(len(clause_text), m.end() + 30)
        window = clause_text[start:end]
        wlow = window.lower()
        dtype = "Duration"
        label = m.group(0)
        for needle, lbl in _DEADLINE_TYPE_HINTS:
            if needle in wlow:
                dtype = lbl
                break
        out.append(
            {
                "type": dtype,
                "label": label.strip(),
                "when": m.group(0).strip(),
                "clauseRef": clause_ref,
            }
        )
    return out


# --------------------------------------------------------------------------
# Classification
# --------------------------------------------------------------------------
@dataclass
class ClassifiedClause:
    category: str
    riskLevel: str
    confidence: float
    matched_pattern: Optional[str]


def _score_pattern(text_low: str, text: str, pat: _Pattern) -> int:
    score = 0
    for kw in pat.keywords:
        if kw in text_low:
            score += 2
    for rx in pat.regex:
        if rx.search(text):
            score += 3
    return score


def classify(clause_text: str) -> ClassifiedClause:
    text = clause_text or ""
    low = text.lower()
    best: Optional[_Pattern] = None
    best_score = 0
    for pat in PATTERNS:
        s = _score_pattern(low, text, pat)
        if s > best_score:
            best_score = s
            best = pat

    if best is None or best_score == 0:
        return ClassifiedClause("Miscellaneous", "standard", 0.4, None)

    # confidence scales with score, capped.
    confidence = min(0.95, 0.5 + best_score * 0.06)
    return ClassifiedClause(best.category, best.baseRisk, round(confidence, 2), best.id)


def _pattern_by_id(pid: Optional[str]) -> Optional[_Pattern]:
    if not pid:
        return None
    for pat in PATTERNS:
        if pat.id == pid:
            return pat
    return None


def detect_risks(clause_text: str, matched_pattern: Optional[str]) -> list[dict]:
    """Detect named risks within a clause. Also runs cross-cutting rules so a
    risk can fire even if the clause was classified under another category."""
    text = clause_text or ""
    found: list[dict] = []
    seen: set[str] = set()

    def run(pat: _Pattern):
        for rule in pat.risks:
            if rule.id in seen:
                continue
            if any(rx.search(text) for rx in rule.regex):
                seen.add(rule.id)
                found.append(
                    {
                        "id": rule.id,
                        "title": rule.title,
                        "severity": rule.severity,
                        "category": pat.category,
                        "plainEnglish": rule.plainEnglish,
                        "whyItMatters": rule.whyItMatters,
                        "negotiationIdea": rule.negotiationIdea,
                    }
                )

    # First the matched pattern, then all others (cross-cutting).
    primary = _pattern_by_id(matched_pattern)
    if primary:
        run(primary)
    for pat in PATTERNS:
        if pat is primary:
            continue
        run(pat)
    return found


def max_risk(levels: list[str]) -> str:
    best = "standard"
    for lv in levels:
        if _RISK_ORDER.get(lv, 0) > _RISK_ORDER.get(best, 0):
            best = lv
    return best
