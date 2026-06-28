"""Compare two stored ContractReports and produce a ComparisonReport.

Deterministic base: for each comparison dimension (category), summarize each
side's clauses and pick which is friendlier using a simple risk-level heuristic.
AI (optional) refines the rows / recommendation / rationale.
"""
from __future__ import annotations

from . import config, prompts, storage
from . import ollama_client as ollama
from .clause_engine import engine


def _clauses_for(report: dict, category: str) -> list[dict]:
    return [c for c in report.get("clauses", []) if c.get("category") == category]


def _side_text(report: dict, category: str) -> str:
    cls = _clauses_for(report, category)
    if not cls:
        return "Not addressed."
    bits = []
    for c in cls[:3]:
        expl = c.get("plainExplanation") or c.get("originalText", "")[:160]
        bits.append(expl.strip())
    return " ".join(bits)[:400] or "Present."


def _side_worst_risk(report: dict, category: str) -> str:
    cls = _clauses_for(report, category)
    if not cls:
        return "absent"
    return engine.max_risk([c.get("riskLevel", "standard") for c in cls])


_RISK_RANK = {"absent": -1, "standard": 0, "review": 1, "attention": 2}


def _favors(a_risk: str, b_risk: str, a_has: bool, b_has: bool) -> str:
    # A side with a present, lower-risk clause is friendlier. Absence is neutral-ish.
    ra, rb = _RISK_RANK[a_risk], _RISK_RANK[b_risk]
    if a_has and not b_has:
        return "a" if a_risk == "standard" else "equal"
    if b_has and not a_has:
        return "b" if b_risk == "standard" else "equal"
    if ra == rb:
        return "equal"
    return "a" if ra < rb else "b"


def _summary_for_ai(report: dict) -> str:
    lines = [f"Type: {report.get('contractType')}", f"Summary: {report.get('summary','')}"]
    for c in report.get("clauses", []):
        lines.append(f"- ({c['category']}/{c['riskLevel']}) {c.get('plainExplanation','')[:160]}")
    return "\n".join(lines)[:3500]


def compare(id_a: str, id_b: str, requested_model: str | None = None) -> dict:
    ra = storage.get_report(id_a)
    rb = storage.get_report(id_b)
    if ra is None or rb is None:
        raise KeyError("one or both contracts not found")

    # Build deterministic rows across the union of present categories + standard dims.
    present = {c["category"] for c in ra.get("clauses", [])} | {
        c["category"] for c in rb.get("clauses", [])
    }
    dims = [(cat, label) for cat, label in config.COMPARISON_DIMENSIONS if cat in present]
    if not dims:
        dims = config.COMPARISON_DIMENSIONS[:5]

    rows = []
    fav_tally = {"a": 0, "b": 0, "equal": 0}
    for cat, label in dims:
        a_has = bool(_clauses_for(ra, cat))
        b_has = bool(_clauses_for(rb, cat))
        a_risk = _side_worst_risk(ra, cat)
        b_risk = _side_worst_risk(rb, cat)
        favors = _favors(a_risk, b_risk, a_has, b_has)
        fav_tally[favors] += 1
        rows.append(
            {
                "dimension": label,
                "a": _side_text(ra, cat),
                "b": _side_text(rb, cat),
                "favors": favors,
                "note": _note(a_has, b_has, a_risk, b_risk),
            }
        )

    recommendation = max(fav_tally, key=lambda k: fav_tally[k]) if any(fav_tally.values()) else "equal"
    if fav_tally["a"] == fav_tally["b"]:
        recommendation = "equal"
    rationale = (
        f"Across {len(rows)} dimensions, contract A looks friendlier on "
        f"{fav_tally['a']}, contract B on {fav_tally['b']}, and they're comparable on "
        f"{fav_tally['equal']}."
    )

    # ---- AI refinement (best-effort) ----
    if not config.DISABLE_AI and ollama.is_running():
        model = ollama.resolve_model(requested_model)
        res = ollama.generate_json(
            prompts.compare(_summary_for_ai(ra), _summary_for_ai(rb), [d[1] for d in dims]),
            model,
            fallback=None,
        )
        if isinstance(res, dict):
            ai_rows = res.get("rows")
            if isinstance(ai_rows, list) and ai_rows:
                merged = []
                for r in ai_rows:
                    if not isinstance(r, dict):
                        continue
                    fav = r.get("favors")
                    merged.append(
                        {
                            "dimension": str(r.get("dimension", "")),
                            "a": str(r.get("a", "")),
                            "b": str(r.get("b", "")),
                            "favors": fav if fav in ("a", "b", "equal") else "equal",
                            "note": str(r.get("note", "")),
                        }
                    )
                if merged:
                    rows = merged
            rec = res.get("recommendation")
            if rec in ("a", "b", "equal"):
                recommendation = rec
            if res.get("rationale"):
                rationale = str(res["rationale"]).strip()

    report = {
        "a": {"id": ra["id"], "fileName": ra["fileName"], "contractType": ra["contractType"]},
        "b": {"id": rb["id"], "fileName": rb["fileName"], "contractType": rb["contractType"]},
        "rows": rows,
        "recommendation": recommendation,
        "rationale": rationale,
        "disclaimer": config.DISCLAIMER,
    }
    storage.write_json("comparisons", f"{id_a}__{id_b}.json", report)
    return report


def _note(a_has: bool, b_has: bool, a_risk: str, b_risk: str) -> str:
    if not a_has and not b_has:
        return "Neither contract addresses this directly."
    if a_has and not b_has:
        return "Only contract A covers this."
    if b_has and not a_has:
        return "Only contract B covers this."
    if a_risk == b_risk:
        return "Both look broadly similar here."
    return "One side's wording is gentler than the other's."
