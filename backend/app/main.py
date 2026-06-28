"""FastAPI app factory + all routes (the API_CONTRACT.md surface).

Everything runs locally. CORS allows the Next.js dev origin. Errors return
{"error": ..., "hint"?: ...} with a fitting status; if Ollama is required but
down we return 503 with the start hint.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, File, Form, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from . import analyzer, chat, comparison, config, demo, reporting, storage
from . import ollama_client as ollama
from .schemas import (
    AskRequest,
    AskResponse,
    ClauseExplainRequest,
    ClauseExplainResponse,
    CompareRequest,
    DemoAnalyzeRequest,
)
from . import prompts


def _err(status: int, message: str, hint: str | None = None) -> JSONResponse:
    body: dict = {"error": message}
    if hint:
        body["hint"] = hint
    return JSONResponse(status_code=status, content=body)


@asynccontextmanager
async def _lifespan(app: FastAPI):
    config.ensure_dirs()
    storage.init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="ThatContract", version="1.0.0", docs_url="/docs", lifespan=_lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[config.FRONTEND_ORIGIN],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ------------------------------------------------------------------
    # Health & Ollama
    # ------------------------------------------------------------------
    @app.get("/api/health")
    def health():
        return {"status": "ok", "service": "thatcontract-backend"}

    @app.get("/api/ollama")
    def ollama_status():
        return ollama.status()

    # ------------------------------------------------------------------
    # Analyze
    # ------------------------------------------------------------------
    @app.post("/api/analyze")
    async def analyze_endpoint(
        file: UploadFile = File(...),
        model: str | None = Form(default=None),
    ):
        try:
            data = await file.read()
        except Exception as exc:
            return _err(400, f"Could not read the uploaded file: {exc}")
        if not data:
            return _err(400, "The uploaded file is empty.")

        try:
            report = analyzer.analyze(file.filename or "contract", data, model)
        except Exception as exc:  # pragma: no cover - defensive
            return _err(500, f"Analysis failed: {exc}")

        notes = report.pop("_notes", [])
        try:
            storage.save_contract(
                report, data.decode("utf-8", errors="replace"), notes
            )
        except Exception:
            pass  # storage failure must not block returning the report
        return report

    # ------------------------------------------------------------------
    # Contracts CRUD
    # ------------------------------------------------------------------
    @app.get("/api/contracts")
    def list_contracts():
        return storage.list_contracts()

    @app.get("/api/contracts/{cid}")
    def get_contract(cid: str):
        report = storage.get_report(cid)
        if report is None:
            return _err(404, "Contract not found.")
        report.pop("_notes", None)
        return report

    @app.delete("/api/contracts/{cid}")
    def delete_contract(cid: str):
        existed = storage.delete_contract(cid)
        if not existed:
            return _err(404, "Contract not found.")
        return {"deleted": True}

    # ------------------------------------------------------------------
    # Clause explain
    # ------------------------------------------------------------------
    @app.post("/api/clause/explain", response_model=ClauseExplainResponse)
    def clause_explain(req: ClauseExplainRequest):
        report = storage.get_report(req.contractId)
        if report is None:
            return _err(404, "Contract not found.")
        clause = next(
            (c for c in report.get("clauses", []) if c["id"] == req.clauseId), None
        )
        if clause is None:
            return _err(404, "Clause not found in that contract.")

        ctype = report.get("contractType", "contract")
        use_ai = not config.DISABLE_AI and ollama.is_running()
        explanation = ""
        if use_ai:
            model = ollama.resolve_model(req.model)
            res = ollama.generate_json(
                prompts.simple_explain(clause["originalText"], req.mode, ctype),
                model,
                fallback=None,
            )
            if isinstance(res, dict) and res.get("explanation"):
                explanation = str(res["explanation"]).strip()

        if not explanation:
            explanation = _explain_fallback(clause, req.mode)

        return {"explanation": explanation, "mode": req.mode}

    # ------------------------------------------------------------------
    # Ask (grounded chat)
    # ------------------------------------------------------------------
    @app.post("/api/ask", response_model=AskResponse)
    def ask(req: AskRequest):
        if not req.question.strip():
            return _err(400, "Please include a question.")
        try:
            return chat.answer(req.contractId, req.question, req.model)
        except KeyError:
            return _err(404, "Contract not found.")
        except Exception as exc:  # pragma: no cover
            return _err(500, f"Could not answer: {exc}")

    # ------------------------------------------------------------------
    # Compare
    # ------------------------------------------------------------------
    @app.post("/api/compare")
    def compare_endpoint(req: CompareRequest):
        try:
            return comparison.compare(req.contractIdA, req.contractIdB, req.model)
        except KeyError:
            return _err(404, "One or both contracts not found.")
        except Exception as exc:  # pragma: no cover
            return _err(500, f"Comparison failed: {exc}")

    # ------------------------------------------------------------------
    # Report download
    # ------------------------------------------------------------------
    @app.get("/api/report/{cid}")
    def report_endpoint(cid: str, format: str = Query("html")):
        report = storage.get_report(cid)
        if report is None:
            return _err(404, "Contract not found.")
        report.pop("_notes", None)
        fmt = (format or "html").lower()
        base = (report.get("fileName") or cid).rsplit(".", 1)[0]
        if fmt == "json":
            content = reporting.to_json(report)
            return Response(
                content=content,
                media_type="application/json",
                headers={"Content-Disposition": f'attachment; filename="{base}.json"'},
            )
        if fmt in ("md", "markdown"):
            content = reporting.to_markdown(report)
            return Response(
                content=content,
                media_type="text/markdown",
                headers={"Content-Disposition": f'attachment; filename="{base}.md"'},
            )
        if fmt == "html":
            content = reporting.to_html(report)
            return Response(
                content=content,
                media_type="text/html",
                headers={"Content-Disposition": f'inline; filename="{base}.html"'},
            )
        return _err(400, f"Unknown format '{format}'. Use html, md, or json.")

    # ------------------------------------------------------------------
    # Demo
    # ------------------------------------------------------------------
    @app.get("/api/demo")
    def demo_list():
        return demo.list_demos()

    @app.post("/api/demo/{key}/analyze")
    def demo_analyze(key: str, req: DemoAnalyzeRequest | None = None):
        model = req.model if req else None
        try:
            return demo.analyze_demo(key, model)
        except KeyError:
            return _err(404, f"Unknown demo '{key}'.")
        except FileNotFoundError:
            return _err(500, "Demo file is missing on the server.")
        except Exception as exc:  # pragma: no cover
            return _err(500, f"Demo analysis failed: {exc}")

    # ------------------------------------------------------------------
    # Wipe all local data
    # ------------------------------------------------------------------
    @app.delete("/api/data")
    def wipe_data():
        storage.wipe_all()
        return {"deleted": True}

    return app


def _explain_fallback(clause: dict, mode: str) -> str:
    base = clause.get("plainExplanation") or clause.get("whatItMeans") or clause.get("originalText", "")[:240]
    cat = clause.get("category", "clause")
    if mode == "bullets":
        bits = [clause.get("plainExplanation"), clause.get("whyExists"), clause.get("potentialRisk"), clause.get("negotiationSuggestion")]
        bullets = [f"- {b}" for b in bits if b]
        return "\n".join(bullets) or f"- This is a {cat} clause.\n- {base}"
    if mode == "example":
        return clause.get("exampleScenario") or f"For example, this {cat.lower()} clause applies when a related situation comes up. {base}"
    if mode == "story":
        return f"Imagine you're partway through this agreement. The {cat.lower()} clause is the part that kicks in here: {base}"
    return base


# Module-level app for `uvicorn app.main:app`.
app = create_app()
