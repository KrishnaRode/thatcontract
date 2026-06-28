# ThatContract — Shared API Contract (authoritative)

Backend: FastAPI at `http://localhost:8000`. Frontend: Next.js at `http://localhost:3000`,
reads base URL from `NEXT_PUBLIC_API_BASE` (default `http://localhost:8000`).

All bodies are JSON unless noted. All endpoints are prefixed `/api`. CORS allows
`http://localhost:3000`. Nothing leaves the machine.

## Enums

- `health`: `"standard" | "attention" | "high_risk"`  (UI: 🟢 Looks Standard / 🟡 Needs Attention / 🔴 High Risk)
- `riskLevel` (per clause/risk): `"standard" | "review" | "attention"`  (green / yellow / red)
- `source`: `"deterministic" | "ai" | "hybrid"`
- `explainMode`: `"simple" | "story" | "example" | "bullets"`
- highlight colors: green=standard, yellow=review, red=attention, blue=financial, purple=deadline

## Core types

```jsonc
// ContractReport — the big object returned by analyze and stored locally
{
  "id": "string",                  // uuid
  "fileName": "string",
  "contractType": "string",        // e.g. "Employment Contract"
  "pageCount": 3,
  "createdAt": "ISO-8601 string",
  "model": "string",               // model actually used
  "health": "standard|attention|high_risk",
  "summary": "string",             // plain-English overview, 3-6 sentences
  "readingTimeMin": 4,
  "counts": { "clauses": 12, "risks": 3, "opportunities": 4, "money": 5, "deadlines": 2 },
  "clauses": [{
    "id": "string",
    "category": "string",          // one of the Clause Categories
    "title": "string",
    "originalText": "string",
    "plainExplanation": "string",
    "whyExists": "string",
    "whatItMeans": "string",
    "exampleScenario": "string",
    "potentialRisk": "string",
    "negotiationSuggestion": "string",
    "ifIgnored": "string",
    "relatedClauseIds": ["string"],
    "riskLevel": "standard|review|attention",
    "confidence": 0.0,             // 0..1
    "source": "deterministic|ai|hybrid"
  }],
  "risks": [{
    "id": "string", "title": "string", "severity": "standard|review|attention",
    "category": "string", "plainEnglish": "string", "whyItMatters": "string",
    "example": "string", "negotiationIdea": "string", "saferWording": "string",
    "clauseId": "string|null"
  }],
  "money": [{
    "id": "string", "type": "string", "amount": "string", "currency": "string",
    "frequency": "string", "clauseRef": "string", "riskLevel": "standard|review|attention",
    "plainEnglish": "string"
  }],
  "deadlines": [{
    "id": "string", "type": "string", "label": "string", "when": "string",
    "clauseRef": "string", "plainEnglish": "string"
  }],
  "missingClauses": [{ "category": "string", "label": "string", "whyExpected": "string" }],
  "thingsWorthDiscussing": ["string"],   // collaborative negotiation prompts
  "thingsToNotice": ["string"],          // gentle attention items
  "disclaimer": "string"
}
```

## Endpoints

| Method | Path | Body / Query | Returns |
|---|---|---|---|
| GET | `/api/health` | — | `{ "status": "ok", "service": "thatcontract-backend" }` |
| GET | `/api/ollama` | — | `{ "running": bool, "models": ["llama3.2:latest", ...], "default": "llama3.2" }` |
| POST | `/api/analyze` | multipart: `file`, optional `model` | `ContractReport` (runs full pipeline, stores locally) |
| GET | `/api/contracts` | — | `[{ "id","fileName","contractType","health","createdAt" }]` |
| GET | `/api/contracts/{id}` | — | `ContractReport` |
| DELETE | `/api/contracts/{id}` | — | `{ "deleted": true }` |
| POST | `/api/clause/explain` | `{ "contractId","clauseId","mode": explainMode, "model"? }` | `{ "explanation": "string", "mode": explainMode }` |
| POST | `/api/ask` | `{ "contractId","question","model"? }` | `{ "answer": "string", "citedClauseIds": ["string"], "groundagey": bool }` |
| POST | `/api/compare` | `{ "contractIdA","contractIdB","model"? }` | `ComparisonReport` (see below) |
| GET | `/api/report/{id}?format=html\|md\|json` | — | file download (text/html, text/markdown, application/json) |
| GET | `/api/demo` | — | `[{ "key","name","contractType" }]` |
| POST | `/api/demo/{key}/analyze` | optional `{ "model"? }` | `ContractReport` (analyzes a bundled sample) |
| DELETE | `/api/data` | — | `{ "deleted": true }` (wipes all local data) |

```jsonc
// ComparisonReport
{
  "a": { "id": "string", "fileName": "string", "contractType": "string" },
  "b": { "id": "string", "fileName": "string", "contractType": "string" },
  "rows": [{ "dimension": "Salary", "a": "string", "b": "string", "favors": "a|b|equal", "note": "string" }],
  "recommendation": "a|b|equal",
  "rationale": "string",
  "disclaimer": "string"
}
```

## Behavior notes

- `/api/analyze` is synchronous; the frontend shows rotating progress text while awaiting.
- Errors return `{ "error": "string", "hint"?: "string" }` with a fitting HTTP status.
- If Ollama is down: status 503, `error: "ThatContract needs Ollama running locally."`,
  `hint: "Start it using: ollama serve"`.
- Model is a *preference*: backend uses it if installed, else auto-detects the best installed
  model. The chosen model is echoed in `ContractReport.model`.
- The AI **enriches** the deterministic clause engine; it never replaces it. Every clause has a
  `source`. AI output is strict JSON with repair + one retry + graceful fallback.
- Always include the legal disclaimer in reports and chat answers.
