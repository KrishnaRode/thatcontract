"""Bundled demo contracts.

Demos open INSTANTLY: a pre-generated report (committed under demo/reports/) is
loaded into local storage on first use, instead of re-running the slow AI
pipeline every time. If no pre-generated report exists, we fall back to a live
analysis and cache it under a stable id so the next open is instant.
"""
from __future__ import annotations

import json

from . import analyzer, config, storage

# key -> (filename, display name, expected type)
DEMOS: dict[str, tuple[str, str, str]] = {
    "employment": ("employment_contract.txt", "Employment Contract", "Employment Contract"),
    "nda": ("nda.txt", "Non-Disclosure Agreement", "Non-Disclosure Agreement"),
    "rental": ("rental_agreement.txt", "Rental Agreement", "Rental Agreement"),
    "freelance": ("freelance_agreement.txt", "Freelance Agreement", "Freelance Agreement"),
}

# Pre-generated reports live here (committed to the repo).
REPORTS_DIR = config.DEMO_DIR / "reports"


def list_demos() -> list[dict]:
    return [
        {"key": key, "name": name, "contractType": ctype}
        for key, (_, name, ctype) in DEMOS.items()
    ]


def _stable_id(key: str) -> str:
    return f"demo_{key}"


def _source_text(filename: str) -> str:
    path = config.DEMO_DIR / filename
    return path.read_bytes().decode("utf-8", errors="replace") if path.exists() else ""


def analyze_demo(key: str, requested_model: str | None = None) -> dict:
    if key not in DEMOS:
        raise KeyError(f"unknown demo key: {key}")

    filename, _, _ = DEMOS[key]
    stable_id = _stable_id(key)

    # 1) Already analyzed this session / clone — return instantly.
    existing = storage.get_report(stable_id)
    if existing:
        return existing

    # 2) Pre-generated report bundled with the repo — load it in, instantly.
    bundled = REPORTS_DIR / f"{key}.json"
    if bundled.exists():
        report = json.loads(bundled.read_text(encoding="utf-8"))
        report["id"] = stable_id
        storage.save_contract(report, _source_text(filename), [])
        return report

    # 3) No pre-generated report — analyze live (slow) and cache under the id.
    path = config.DEMO_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"demo file missing: {path}")
    data = path.read_bytes()
    report = analyzer.analyze(filename, data, requested_model)
    report["id"] = stable_id
    notes = report.pop("_notes", [])
    storage.save_contract(report, data.decode("utf-8", errors="replace"), notes)
    return report
