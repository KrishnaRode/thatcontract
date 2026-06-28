"""Offline tests — no Ollama required (AI enrichment disabled).

Run: backend/.venv/bin/python -m pytest tests/ -q
"""
from __future__ import annotations

import os
import tempfile

os.environ.setdefault("THATCONTRACT_DISABLE_AI", "1")
os.environ.setdefault("THATCONTRACT_DATA_DIR", tempfile.mkdtemp(prefix="tc_test_"))

from fastapi.testclient import TestClient  # noqa: E402

from app import analyzer, config  # noqa: E402
from app.clause_engine import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas import ContractReport  # noqa: E402

client = TestClient(app)


def _employment_bytes() -> bytes:
    return (config.DEMO_DIR / "employment_contract.txt").read_bytes()


def test_deterministic_report_is_valid():
    report = analyzer.analyze("employment_contract.txt", _employment_bytes(), use_ai=False)
    report.pop("_notes", None)
    model = ContractReport.model_validate(report)  # exact wire shape
    assert model.clauses
    assert model.risks
    assert model.money
    assert model.deadlines
    assert model.contractType == "Employment Contract"
    assert all(c.source == "deterministic" for c in model.clauses)


def test_engine_classification_and_money():
    cls = engine.classify("The Company shall pay an annual salary of Rs. 24,00,000 per annum.")
    assert cls.category in ("Salary", "Payment")
    money = engine.extract_money("Rent of Rs. 45,000 per month and a deposit of $1,500.", "c1")
    assert len(money) == 2
    assert {m["currency"] for m in money} == {"INR", "USD"}


def test_risk_detection():
    risks = engine.detect_risks(
        "The Employee shall not compete for two (2) years. Liability shall be unlimited.",
        None,
    )
    titles = {r["title"] for r in risks}
    assert any("compete" in t.lower() for t in titles)
    assert any("unlimited" in t.lower() for t in titles)


def test_health_endpoint():
    assert client.get("/api/health").json() == {
        "status": "ok",
        "service": "thatcontract-backend",
    }


def test_demo_and_crud_roundtrip():
    demos = client.get("/api/demo").json()
    assert len(demos) == 4
    rep = client.post(f"/api/demo/{demos[0]['key']}/analyze", json={}).json()
    cid = rep["id"]
    assert client.get(f"/api/contracts/{cid}").json()["id"] == cid
    # report formats
    for fmt in ("html", "md", "json"):
        assert client.get(f"/api/report/{cid}?format={fmt}").status_code == 200
    assert client.delete(f"/api/contracts/{cid}").json() == {"deleted": True}
    assert client.get(f"/api/contracts/{cid}").status_code == 404


def test_unknown_demo_404():
    assert client.post("/api/demo/nope/analyze", json={}).status_code == 404
