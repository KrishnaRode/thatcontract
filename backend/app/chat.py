"""Grounded Q&A over a stored ContractReport.

Answers use ONLY the contract's clauses, cite clause ids, clearly say when the
contract does not cover something, and always append the not-legal-advice note.
Falls back to a deterministic keyword search when Ollama is unavailable.
"""
from __future__ import annotations

import re

from . import config, prompts, storage
from . import ollama_client as ollama


def _clauses_block(clauses: list[dict], limit: int = 40) -> str:
    lines = []
    for cl in clauses[:limit]:
        text = (cl.get("originalText") or "").strip().replace("\n", " ")
        if len(text) > 600:
            text = text[:600] + "…"
        lines.append(f"[{cl['id']}] ({cl['category']}) {cl.get('title','')}: {text}")
    return "\n".join(lines)


def _keyword_search(question: str, clauses: list[dict]) -> list[dict]:
    terms = [t.lower() for t in re.findall(r"\w+", question) if len(t) > 3]
    scored = []
    for cl in clauses:
        hay = (cl.get("originalText", "") + " " + cl.get("title", "") + " " + cl.get("category", "")).lower()
        score = sum(hay.count(t) for t in terms)
        if score:
            scored.append((score, cl))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [cl for _, cl in scored[:3]]


def _append_disclaimer(text: str) -> str:
    note = "Note: " + config.DISCLAIMER
    if config.DISCLAIMER[:30] in text:
        return text
    return f"{text.rstrip()}\n\n{note}"


def answer(contract_id: str, question: str, requested_model: str | None = None) -> dict:
    report = storage.get_report(contract_id)
    if report is None:
        raise KeyError("contract not found")

    clauses = report.get("clauses", [])
    contract_type = report.get("contractType", "contract")

    use_ai = not config.DISABLE_AI and ollama.is_running()
    model = ollama.resolve_model(requested_model)

    result_answer = ""
    cited: list[str] = []
    grounded = True

    if use_ai:
        block = _clauses_block(clauses)
        res = ollama.generate_json(
            prompts.chat(question, block, contract_type), model, fallback=None
        )
        if isinstance(res, dict):
            result_answer = str(res.get("answer", "")).strip()
            raw_cited = res.get("citedClauseIds", [])
            if isinstance(raw_cited, list):
                valid_ids = {c["id"] for c in clauses}
                cited = [str(x) for x in raw_cited if str(x) in valid_ids]
            grounded = bool(res.get("grounded", True)) and bool(cited)

    if not result_answer:
        # deterministic fallback
        matches = _keyword_search(question, clauses)
        if matches:
            cited = [m["id"] for m in matches]
            bits = []
            for m in matches:
                expl = m.get("plainExplanation") or m.get("originalText", "")[:240]
                bits.append(f"In the {m['category']} clause ({m['title']}): {expl}")
            result_answer = (
                "Based on the parts of the contract most relevant to your question:\n\n"
                + "\n\n".join(bits)
            )
            grounded = True
        else:
            result_answer = (
                "I couldn't find anything in this contract that addresses your question. "
                "It may simply not be covered by the document."
            )
            grounded = False

    entry_answer = _append_disclaimer(result_answer)
    storage.append_chat(
        contract_id,
        {"question": question, "answer": entry_answer, "citedClauseIds": cited, "grounded": grounded},
    )
    return {"answer": entry_answer, "citedClauseIds": cited, "groundagey": grounded}
