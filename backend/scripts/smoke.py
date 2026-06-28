"""Offline smoke check for ThatContract.

Runs the analyzer on the bundled employment contract with AI enrichment
DISABLED (Ollama assumed absent) and asserts a full, valid ContractReport is
produced — non-empty clauses, at least one risk, and money + deadlines present.

Usage:
    backend/.venv/bin/python scripts/smoke.py
Exit code 0 == pass.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Make `app` importable when run from anywhere.
BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from app import analyzer, config  # noqa: E402
from app.schemas import ContractReport  # noqa: E402


def main() -> int:
    demo_file = config.DEMO_DIR / "employment_contract.txt"
    assert demo_file.exists(), f"missing demo file: {demo_file}"
    data = demo_file.read_bytes()

    # AI explicitly disabled -> deterministic-only path.
    report = analyzer.analyze("employment_contract.txt", data, use_ai=False)
    report.pop("_notes", None)

    # 1. Validates against the Pydantic contract model (exact JSON shape).
    model = ContractReport.model_validate(report)

    # 2. Content assertions.
    assert model.clauses, "expected non-empty clauses"
    assert model.risks, "expected at least one risk"
    assert model.money, "expected money items"
    assert model.deadlines, "expected deadlines"
    assert model.summary.strip(), "expected a summary"
    assert model.disclaimer.strip(), "expected a disclaimer"
    assert model.contractType == "Employment Contract", f"type={model.contractType}"
    assert model.model == "deterministic (offline)", f"model={model.model}"

    # Every clause must carry a deterministic source when AI is off.
    for c in model.clauses:
        assert c.source == "deterministic", f"clause {c.id} source={c.source}"
        assert c.category, "clause missing category"
        assert c.plainExplanation.strip(), "clause missing fallback explanation"

    # Spot-check that key risks fired (broad IP / non-compete / etc.)
    titles = {r.title for r in model.risks}
    print("Detected risks:", sorted(titles))

    print(
        f"PASS — type={model.contractType} health={model.health} "
        f"clauses={len(model.clauses)} risks={len(model.risks)} "
        f"money={len(model.money)} deadlines={len(model.deadlines)} "
        f"missing={len(model.missingClauses)} "
        f"discuss={len(model.thingsWorthDiscussing)} notice={len(model.thingsToNotice)} "
        f"readingMin={model.readingTimeMin} pages={model.pageCount}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
