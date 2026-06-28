"""Split raw contract text into logical clauses.

Strategy (deterministic, order preserved):
  1. Normalize line endings & whitespace.
  2. Detect clause boundaries by, in priority order:
       - numbered headings: "1.", "1.1", "12)", "Section 4", "Article V", "Clause 3"
       - ALL-CAPS heading lines (e.g. "CONFIDENTIALITY")
       - blank-line separated blocks (fallback)
  3. Capture an optional heading/title and the body for each clause.

Returns a list of SegmentedClause(title, text). Robust to messy input.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class SegmentedClause:
    title: str
    text: str


# Numbered / sectioned heading at the start of a line.
_HEADING_RE = re.compile(
    r"""^\s*(
        (?:section|article|clause|schedule|annexure|appendix)\s+[\w.\-]+      # Section 4 / Article V
        | \d+(?:\.\d+)*\.?\)?                                                  # 1  1.  1.1  12)
        | [A-Z]\.                                                              # A.
        | \([a-zA-Z0-9]+\)                                                     # (a) (1)
    )\s*[:.\)-]?\s*(.*)$""",
    re.VERBOSE | re.IGNORECASE,
)

# A line that is essentially an ALL-CAPS heading.
_CAPS_RE = re.compile(r"^[A-Z0-9][A-Z0-9 &/,'\-\(\)]{2,60}$")


def _is_caps_heading(line: str) -> bool:
    s = line.strip()
    if not s or len(s) > 70:
        return False
    if not _CAPS_RE.match(s):
        return False
    letters = [c for c in s if c.isalpha()]
    if len(letters) < 3:
        return False
    # Must be (almost) entirely uppercase.
    upper = sum(1 for c in letters if c.isupper())
    return upper / len(letters) >= 0.9


def _clean_title(raw: str) -> str:
    t = re.sub(r"\s+", " ", raw or "").strip(" :.-\t")
    return t[:80]


def segment(text: str) -> list[SegmentedClause]:
    if not text or not text.strip():
        return []

    # Normalize.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")

    clauses: list[SegmentedClause] = []
    cur_title = ""
    cur_lines: list[str] = []
    has_structured = False

    def flush():
        body = "\n".join(cur_lines).strip()
        if body or cur_title:
            clauses.append(SegmentedClause(title=_clean_title(cur_title), text=body))

    for line in lines:
        stripped = line.strip()

        # Numbered/section heading?
        m = _HEADING_RE.match(line)
        is_caps = _is_caps_heading(line)

        if m or is_caps:
            # Start a new clause. Flush the previous one.
            if cur_lines or cur_title:
                flush()
            has_structured = True
            if m:
                num = m.group(1).strip()
                rest = (m.group(2) or "").strip()
                cur_title = f"{num} {rest}".strip() if rest else num
                cur_lines = [stripped] if rest else []
                # keep the full original line as part of body for context
                if rest:
                    cur_lines = []  # title already captures it; body continues below
            else:  # caps heading
                cur_title = stripped
                cur_lines = []
            continue

        cur_lines.append(line)

    flush()

    # If we never found structured headings, fall back to blank-line blocks.
    if not has_structured:
        clauses = _segment_by_blank_lines(text)

    # Drop empty fragments and merge tiny orphan fragments into neighbors.
    cleaned = _post_clean(clauses)
    return cleaned


def _segment_by_blank_lines(text: str) -> list[SegmentedClause]:
    blocks = re.split(r"\n\s*\n", text)
    out: list[SegmentedClause] = []
    for b in blocks:
        body = b.strip()
        if not body:
            continue
        # Use the first line as a pseudo-title if it is short.
        first = body.split("\n", 1)[0].strip()
        title = _clean_title(first) if len(first) <= 70 else ""
        out.append(SegmentedClause(title=title, text=body))
    return out


def _post_clean(clauses: list[SegmentedClause]) -> list[SegmentedClause]:
    out: list[SegmentedClause] = []
    for c in clauses:
        body = (c.text or "").strip()
        title = (c.title or "").strip()
        if not body and not title:
            continue
        # Very short fragments (< 12 chars and no title) merge into previous.
        if len(body) < 12 and not title and out:
            out[-1] = SegmentedClause(out[-1].title, (out[-1].text + "\n" + body).strip())
            continue
        # If body is empty but we have a title (heading with no text yet), still keep,
        # the body may genuinely be the heading.
        if not body:
            body = title
        out.append(SegmentedClause(title=title, text=body))
    return out
