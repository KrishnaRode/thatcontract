"""Pipeline orchestration: bytes in -> ContractReport out.

Stages:
  1. extract text (+ optional OCR, graceful)
  2. detect contract type (heuristic; AI refines if available)
  3. segment into clauses
  4. deterministic clause engine: classify, risk, money, deadlines
  5. AI ENRICHMENT (best-effort): fills plainExplanation / whyExists / example /
     negotiation / summary / discussion lists. If Ollama is unavailable, fall
     back to deterministic text so a full valid ContractReport is still produced.
  6. assemble: health, counts, reading time, missing clauses, notice/discuss lists

AI never replaces deterministic results — every clause carries a `source`.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from typing import Optional

from . import config, prompts
from .clause_engine import engine
from .documents import extract as extract_mod
from .documents import segment as segment_mod
from . import ollama_client as ollama


# --------------------------------------------------------------------------
# Heuristic contract-type detection (offline base; AI may refine)
# --------------------------------------------------------------------------
_TYPE_HINTS: list[tuple[str, list[str]]] = [
    ("Non-Disclosure Agreement", ["non-disclosure", "nondisclosure", "nda ", "confidentiality agreement", "disclosing party", "receiving party"]),
    ("Employment Contract", ["employment", "employee", "employer", "appointment", "ctc", "designation", "probation", "salary"]),
    ("Rental Agreement", ["rental", "tenant", "landlord", "lease of", "leave and license", "premises", "vacate"]),
    ("Lease Agreement", ["lease", "lessor", "lessee", "demised premises"]),
    ("Freelance Agreement", ["freelance", "freelancer", "independent contractor", "statement of work", "deliverables"]),
    ("Consulting Agreement", ["consultant", "consulting", "advisory services"]),
    ("Service Agreement", ["service agreement", "services agreement", "scope of services", "service provider"]),
    ("Sales Contract", ["sale of goods", "purchase order", "seller", "buyer", "goods sold"]),
    ("Partnership Agreement", ["partnership", "partners", "profit sharing", "capital contribution"]),
    ("Loan Agreement", ["loan", "borrower", "lender", "principal amount", "repayment"]),
    ("Terms of Service", ["terms of service", "terms of use", "user agreement"]),
    ("Privacy Policy", ["privacy policy", "personal data", "data we collect"]),
]


def detect_type_heuristic(text: str) -> str:
    low = text.lower()
    best, best_score = "General Contract", 0
    for ctype, hints in _TYPE_HINTS:
        score = sum(1 for h in hints if h in low)
        if score > best_score:
            best_score = score
            best = ctype
    return best


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def _uid(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _reading_time(text: str) -> int:
    words = len(re.findall(r"\w+", text))
    return max(1, round(words / config.WORDS_PER_MINUTE))


def _title_from(seg_title: str, category: str, text: str) -> str:
    if seg_title and len(seg_title) >= 3:
        return seg_title[:80]
    # derive from first sentence
    first = re.split(r"[.\n]", text.strip(), 1)[0].strip()
    if 3 <= len(first) <= 70:
        return first
    return category


# --------------------------------------------------------------------------
# Main entry point
# --------------------------------------------------------------------------
def analyze(
    file_name: str,
    data: bytes,
    requested_model: Optional[str] = None,
    *,
    use_ai: Optional[bool] = None,
) -> dict:
    """Run the full pipeline and return a ContractReport dict.

    `use_ai=None` -> auto (use AI iff Ollama is reachable and not globally disabled).
    `use_ai=False` -> deterministic-only (used by the offline smoke test).
    """
    # ---- 1. extract -----------------------------------------------------
    ex = extract_mod.extract(file_name, data)
    text = ex.text or ""
    notes = list(ex.notes)

    # ---- model resolution ----------------------------------------------
    if use_ai is None:
        use_ai = not config.DISABLE_AI and ollama.is_running()
    installed = []
    if use_ai:
        try:
            installed = ollama.list_models()
        except ollama.OllamaError:
            use_ai = False
    model = ollama.resolve_model(requested_model, installed)

    def ai_json(prompt: str, fallback):
        if not use_ai:
            return fallback
        try:
            return ollama.generate_json(prompt, model, fallback=fallback)
        except ollama.OllamaError:
            return fallback
        except Exception:
            return fallback

    # ---- 2. contract type ----------------------------------------------
    contract_type = detect_type_heuristic(text)
    ai_type = ai_json(prompts.detect_type(text, config.CONTRACT_TYPES), None)
    if isinstance(ai_type, dict):
        ct = ai_type.get("contractType")
        if ct in config.CONTRACT_TYPES:
            contract_type = ct

    # ---- 3. segment -----------------------------------------------------
    segments = segment_mod.segment(text)
    if not segments and text.strip():
        segments = [segment_mod.SegmentedClause(title="", text=text.strip())]

    # ---- 4 + 5. per-clause deterministic engine + AI enrichment --------
    clauses: list[dict] = []
    all_risks: list[dict] = []
    all_money: list[dict] = []
    all_deadlines: list[dict] = []
    categories: list[str] = []
    risk_levels: list[str] = []

    for seg in segments:
        ctext = seg.text.strip()
        if not ctext:
            continue
        cid = _uid("c")
        cls = engine.classify(ctext)
        categories.append(cls.category)

        # risks within this clause
        det_risks = engine.detect_risks(ctext, cls.matched_pattern)
        clause_risk = engine.max_risk([cls.riskLevel] + [r["severity"] for r in det_risks])
        risk_levels.append(clause_risk)

        # money & deadlines reference this clause
        for m in engine.extract_money(ctext, cid):
            m["id"] = _uid("m")
            m["riskLevel"] = "standard"
            all_money.append(m)
        for d in engine.extract_deadlines(ctext, cid):
            d["id"] = _uid("d")
            all_deadlines.append(d)

        clause = {
            "id": cid,
            "category": cls.category,
            "title": _title_from(seg.title, cls.category, ctext),
            "originalText": ctext,
            "plainExplanation": "",
            "whyExists": "",
            "whatItMeans": "",
            "exampleScenario": "",
            "potentialRisk": "",
            "negotiationSuggestion": "",
            "ifIgnored": "",
            "relatedClauseIds": [],
            "riskLevel": clause_risk,
            "confidence": cls.confidence,
            "source": "deterministic",
        }

        # ---- AI enrichment for this clause (best-effort) ----
        enriched = ai_json(
            prompts.clause_explain(ctext, cls.category, contract_type), None
        )
        if isinstance(enriched, dict):
            for k in (
                "plainExplanation",
                "whyExists",
                "whatItMeans",
                "exampleScenario",
                "potentialRisk",
                "negotiationSuggestion",
                "ifIgnored",
            ):
                v = enriched.get(k)
                if isinstance(v, str) and v.strip():
                    clause[k] = v.strip()
            clause["source"] = "hybrid"
            clause["confidence"] = round(min(0.98, clause["confidence"] + 0.05), 2)

        # Deterministic fallbacks so every field is meaningful even offline.
        _fill_clause_fallbacks(clause, det_risks)

        clauses.append(clause)

        # promote clause-level risks to the report-level risks list
        for r in det_risks:
            risk = {
                "id": _uid("r"),
                "title": r["title"],
                "severity": r["severity"],
                "category": r["category"],
                "plainEnglish": r["plainEnglish"],
                "whyItMatters": r["whyItMatters"],
                "example": "",
                "negotiationIdea": r["negotiationIdea"],
                "saferWording": "",
                "clauseId": cid,
            }
            # AI enrich the risk (best-effort)
            er = ai_json(prompts.risk_enrich(r["title"], ctext, contract_type), None)
            if isinstance(er, dict):
                for k in ("plainEnglish", "whyItMatters", "example", "negotiationIdea", "saferWording"):
                    v = er.get(k)
                    if isinstance(v, str) and v.strip():
                        risk[k] = v.strip()
            all_risks.append(risk)
            # flag money/deadlines in a risky clause
            for m in all_money:
                if m["clauseRef"] == cid and r["severity"] in ("review", "attention"):
                    m["riskLevel"] = engine.max_risk([m["riskLevel"], r["severity"]])

    # ---- relate clauses sharing a category ------------------------------
    _link_related(clauses)

    # ---- money / deadline plain-English (AI optional) -------------------
    for m in all_money:
        if not m.get("plainEnglish"):
            res = ai_json(prompts.money_explain(m, contract_type), None)
            if isinstance(res, dict) and res.get("plainEnglish"):
                m["plainEnglish"] = str(res["plainEnglish"]).strip()
            else:
                m["plainEnglish"] = _money_fallback(m)
    for d in all_deadlines:
        if not d.get("plainEnglish"):
            res = ai_json(prompts.deadline_explain(d, contract_type), None)
            if isinstance(res, dict) and res.get("plainEnglish"):
                d["plainEnglish"] = str(res["plainEnglish"]).strip()
            else:
                d["plainEnglish"] = f"This refers to a {d['type'].lower()} of {d['when']}."

    # ---- summary --------------------------------------------------------
    summary = ""
    res = ai_json(prompts.summary(contract_type, categories, text), None)
    if isinstance(res, dict) and res.get("summary"):
        summary = str(res["summary"]).strip()
    if not summary:
        summary = _summary_fallback(contract_type, categories, all_risks, len(clauses))

    # ---- missing clauses (deterministic base) ---------------------------
    missing = _missing_clauses(contract_type, categories)

    # ---- discussion / notice lists --------------------------------------
    risk_titles = [r["title"] for r in all_risks]
    discuss: list[str] = []
    notice: list[str] = []
    res = ai_json(prompts.discussion_points(contract_type, risk_titles, text), None)
    if isinstance(res, dict):
        d = res.get("thingsWorthDiscussing")
        n = res.get("thingsToNotice")
        if isinstance(d, list):
            discuss = [str(x).strip() for x in d if str(x).strip()][:6]
        if isinstance(n, list):
            notice = [str(x).strip() for x in n if str(x).strip()][:6]
    if not discuss:
        discuss = _discuss_fallback(all_risks, missing)
    if not notice:
        notice = _notice_fallback(all_risks)

    # ---- health & counts ------------------------------------------------
    health = _compute_health(risk_levels, all_risks)
    counts = {
        "clauses": len(clauses),
        "risks": len(all_risks),
        "opportunities": len(discuss) + len(missing),
        "money": len(all_money),
        "deadlines": len(all_deadlines),
    }

    report = {
        "id": _uid("rep"),
        "fileName": file_name,
        "contractType": contract_type,
        "pageCount": ex.pageCount,
        "createdAt": _now_iso(),
        "model": model if use_ai else "deterministic (offline)",
        "health": health,
        "summary": summary,
        "readingTimeMin": _reading_time(text),
        "counts": counts,
        "clauses": clauses,
        "risks": all_risks,
        "money": all_money,
        "deadlines": all_deadlines,
        "missingClauses": missing,
        "thingsWorthDiscussing": discuss,
        "thingsToNotice": notice,
        "disclaimer": config.DISCLAIMER,
    }
    report["_notes"] = notes  # internal; not part of the contract schema
    return report


# --------------------------------------------------------------------------
# Fallback text generators (deterministic, offline-safe)
# --------------------------------------------------------------------------
_WHY_EXISTS = {
    "Salary": "Compensation clauses set out what you are paid and how.",
    "Payment": "Payment clauses define amounts, timing and method so both sides know what to expect.",
    "Deposit": "Deposit clauses secure the agreement and cover potential damages or non-payment.",
    "Termination": "Termination clauses explain how and when the agreement can end.",
    "Notice Period": "Notice-period clauses give each side time to prepare before things change.",
    "Confidentiality": "Confidentiality clauses protect sensitive information shared between the parties.",
    "Non-compete": "Non-compete clauses limit competing activity to protect business interests.",
    "Intellectual Property": "IP clauses clarify who owns the work or ideas created.",
    "Liability": "Liability clauses set the limits of each side's financial responsibility.",
    "Indemnity": "Indemnity clauses decide who covers certain losses or claims.",
    "Jurisdiction": "Jurisdiction clauses choose which laws and courts apply.",
    "Arbitration": "Dispute-resolution clauses set out how disagreements are handled.",
    "Penalty": "Penalty clauses describe consequences for late or missed obligations.",
    "Refund": "Refund clauses say whether and when money can be returned.",
    "Warranty": "Warranty clauses make promises about quality and what happens if they are not met.",
    "Renewal": "Renewal clauses describe how the agreement continues after its first term.",
    "Auto Renewal": "Auto-renewal clauses extend the agreement automatically unless cancelled.",
}


def _fill_clause_fallbacks(clause: dict, det_risks: list[dict]) -> None:
    cat = clause["category"]
    if not clause["plainExplanation"]:
        snippet = clause["originalText"].strip().split("\n", 1)[0][:160]
        clause["plainExplanation"] = (
            f"This is a {cat} clause. In plain terms: {snippet}".strip()
        )
    if not clause["whyExists"]:
        clause["whyExists"] = _WHY_EXISTS.get(
            cat, "This clause sets out part of the agreement between the parties."
        )
    if not clause["whatItMeans"]:
        clause["whatItMeans"] = (
            f"It affects how the {cat.lower()} part of this agreement works for you."
        )
    if not clause["potentialRisk"] and det_risks:
        clause["potentialRisk"] = det_risks[0]["plainEnglish"]
    if not clause["negotiationSuggestion"] and det_risks:
        clause["negotiationSuggestion"] = det_risks[0]["negotiationIdea"]
    if not clause["exampleScenario"]:
        clause["exampleScenario"] = (
            f"For example, this {cat.lower()} clause would apply if a related situation came up during the agreement."
        )
    if not clause["ifIgnored"]:
        clause["ifIgnored"] = (
            "If overlooked, you might be surprised by how this part of the agreement plays out later."
        )


def _money_fallback(m: dict) -> str:
    freq = f" {m['frequency']}" if m.get("frequency") else ""
    return f"A {m['type'].lower()} of {m['currency']} {m['amount']}{freq}."


def _summary_fallback(ctype: str, categories: list[str], risks: list[dict], n_clauses: int) -> str:
    cats = sorted(set(categories) - {"Miscellaneous"})
    cat_list = ", ".join(cats[:6]) if cats else "several standard areas"
    risk_note = (
        "A few points are worth a closer look before signing."
        if risks
        else "Nothing stood out as unusual on a first pass."
    )
    return (
        f"This appears to be a {ctype}. It contains about {n_clauses} clauses covering "
        f"{cat_list}. {risk_note} This is a plain-English overview to help you understand "
        f"the document; it is not legal advice."
    )


def _discuss_fallback(risks: list[dict], missing: list[dict]) -> list[str]:
    out = []
    for r in risks:
        if r.get("negotiationIdea"):
            out.append(r["negotiationIdea"])
    for m in missing[:2]:
        out.append(f"You could ask about adding a clear {m['label']} clause.")
    if not out:
        out = ["The agreement looks fairly standard — you could still confirm any timelines and amounts match what you expect."]
    # de-dup, cap
    seen, uniq = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            uniq.append(x)
    return uniq[:6]


def _notice_fallback(risks: list[dict]) -> list[str]:
    out = []
    for r in risks:
        if r["severity"] in ("review", "attention") and r.get("plainEnglish"):
            out.append(r["plainEnglish"])
    if not out:
        out = ["Nothing major to flag — it's still worth a careful read of the dates and amounts."]
    seen, uniq = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            uniq.append(x)
    return uniq[:6]


def _missing_clauses(ctype: str, categories: list[str]) -> list[dict]:
    expected = config.EXPECTED_CLAUSES.get(ctype, config.EXPECTED_CLAUSES["General Contract"])
    present = set(categories)
    out = []
    for cat, label, why in expected:
        if cat not in present:
            out.append({"category": cat, "label": label, "whyExpected": why})
    return out


def _link_related(clauses: list[dict]) -> None:
    by_cat: dict[str, list[str]] = {}
    for c in clauses:
        by_cat.setdefault(c["category"], []).append(c["id"])
    for c in clauses:
        related = [cid for cid in by_cat.get(c["category"], []) if cid != c["id"]]
        c["relatedClauseIds"] = related[:5]


def _compute_health(clause_levels: list[str], risks: list[dict]) -> str:
    attention = sum(1 for r in risks if r["severity"] == "attention")
    review = sum(1 for r in risks if r["severity"] == "review")
    if attention >= config.HEALTH_HIGH_RISK_ATTENTION or (attention >= 1 and review >= 3):
        return "high_risk"
    if attention >= 1 or review >= config.HEALTH_ATTENTION_REVIEW:
        return "attention"
    return "standard"
