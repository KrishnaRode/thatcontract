"""Pre-generate demo reports so the 'View Demo' experience is instant.

Runs the full AI pipeline once per bundled sample and writes the result to
demo/reports/<key>.json (committed to the repo). Run from the backend dir with
the venv active:  python scripts/pregen_demos.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import analyzer, config, demo  # noqa: E402

MODEL = sys.argv[1] if len(sys.argv) > 1 else "llama3.2"
OUT = config.DEMO_DIR / "reports"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    for key, (filename, name, _) in demo.DEMOS.items():
        path = config.DEMO_DIR / filename
        if not path.exists():
            print(f"  ! missing demo file: {path}")
            continue
        print(f"→ generating '{key}' ({name}) with {MODEL} …", flush=True)
        report = analyzer.analyze(filename, path.read_bytes(), MODEL)
        report["id"] = f"demo_{key}"
        report.pop("_notes", None)
        out = OUT / f"{key}.json"
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        counts = report.get("counts", {})
        print(f"  ✓ {out.name}: {counts}", flush=True)
    print("done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
