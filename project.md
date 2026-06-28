# Project Definition — ThatContract

> Built in the **Free AI. Real Problems. Every Sunday.** series. A larger, two-service
> build (Next.js + FastAPI), like PrepWell — not the single-page LabLens shape.

---

## 1. Identity

| Field            | Value                                                           |
| ---------------- | --------------------------------------------------------------- |
| Product name     | ThatContract                                                    |
| Tagline          | Understand before you sign.                                     |
| Hero statement   | Drop any contract. Understand it in minutes. Everything stays on your laptop. |
| Default model    | `llama3.2` (auto-detects whatever Ollama model you have)         |
| Repo             | https://github.com/KrishnaRode/thatcontract                     |
| Backend          | FastAPI · `http://localhost:8000`                               |
| Frontend         | Next.js · `http://localhost:3000`                               |

---

## 2. The problem this solves

Almost nobody reads contracts, and even fewer understand them. The obvious shortcut —
pasting an offer letter, lease, or NDA into a cloud AI — means handing a private legal
document to a third party. ThatContract explains every clause in plain language, flags what
to notice, extracts money and deadlines, and answers questions — **entirely on your own
machine** via Ollama. It is not a lawyer and gives no legal advice; the goal is
understanding and confidence before you sign.

---

## 3. Input → Output contract

- **Input:** a contract file (PDF / DOCX / TXT / image / scanned PDF).
- **Processing:** extract text → OCR if needed → detect type → segment into clauses →
  deterministic clause engine → best-effort AI enrichment → risks / money / deadlines /
  missing clauses → assembled `ContractReport`. See `API_CONTRACT.md`.
- **Output:** a calm, plain-English report — health, summary, clause explorer, things to
  notice, things worth discussing, money, timeline, missing clauses — plus chat and
  contract comparison. Exportable to HTML / Markdown / JSON.

---

## 4. Product philosophy (do not drift)

- **Understanding, not legal advice.** Always recommend a qualified professional for legal certainty.
- **Local-first.** No cloud, no API keys, no telemetry — nothing leaves the machine.
- **Deterministic engine first, AI enriches.** Rules find the clauses/risks; the LLM explains them.
- **Collaborative tone.** "Things You Should Notice" / "Things Worth Discussing" — never fear-based.

---

## 5. Safety stance

Persistent "not a lawyer / not legal advice" disclaimer in every report and chat answer;
the AI is instructed to ground answers in the actual clauses and to say clearly when
information is absent.
