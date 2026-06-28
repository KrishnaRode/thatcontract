"""Pydantic v2 models — the exact JSON shapes from API_CONTRACT.md.

These are the single source of truth for the wire format. Field names and enum
values match the contract precisely so the parallel frontend can rely on them.
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

# --- Enums (as Literals, matching the contract) ---------------------------
Health = Literal["standard", "attention", "high_risk"]
RiskLevel = Literal["standard", "review", "attention"]
Source = Literal["deterministic", "ai", "hybrid"]
ExplainMode = Literal["simple", "story", "example", "bullets"]
Favors = Literal["a", "b", "equal"]


# --- Core sub-objects -----------------------------------------------------
class Clause(BaseModel):
    id: str
    category: str
    title: str
    originalText: str
    plainExplanation: str = ""
    whyExists: str = ""
    whatItMeans: str = ""
    exampleScenario: str = ""
    potentialRisk: str = ""
    negotiationSuggestion: str = ""
    ifIgnored: str = ""
    relatedClauseIds: list[str] = Field(default_factory=list)
    riskLevel: RiskLevel = "standard"
    confidence: float = 0.0
    source: Source = "deterministic"


class Risk(BaseModel):
    id: str
    title: str
    severity: RiskLevel
    category: str
    plainEnglish: str = ""
    whyItMatters: str = ""
    example: str = ""
    negotiationIdea: str = ""
    saferWording: str = ""
    clauseId: Optional[str] = None


class Money(BaseModel):
    id: str
    type: str
    amount: str
    currency: str
    frequency: str = ""
    clauseRef: str = ""
    riskLevel: RiskLevel = "standard"
    plainEnglish: str = ""


class Deadline(BaseModel):
    id: str
    type: str
    label: str
    when: str
    clauseRef: str = ""
    plainEnglish: str = ""


class MissingClause(BaseModel):
    category: str
    label: str
    whyExpected: str


class Counts(BaseModel):
    clauses: int = 0
    risks: int = 0
    opportunities: int = 0
    money: int = 0
    deadlines: int = 0


class ContractReport(BaseModel):
    id: str
    fileName: str
    contractType: str
    pageCount: int
    createdAt: str
    model: str
    health: Health
    summary: str
    readingTimeMin: int
    counts: Counts
    clauses: list[Clause] = Field(default_factory=list)
    risks: list[Risk] = Field(default_factory=list)
    money: list[Money] = Field(default_factory=list)
    deadlines: list[Deadline] = Field(default_factory=list)
    missingClauses: list[MissingClause] = Field(default_factory=list)
    thingsWorthDiscussing: list[str] = Field(default_factory=list)
    thingsToNotice: list[str] = Field(default_factory=list)
    disclaimer: str


# --- Summary item used by GET /api/contracts ------------------------------
class ContractSummary(BaseModel):
    id: str
    fileName: str
    contractType: str
    health: Health
    createdAt: str


# --- Comparison -----------------------------------------------------------
class ComparisonSide(BaseModel):
    id: str
    fileName: str
    contractType: str


class ComparisonRow(BaseModel):
    dimension: str
    a: str
    b: str
    favors: Favors
    note: str = ""


class ComparisonReport(BaseModel):
    a: ComparisonSide
    b: ComparisonSide
    rows: list[ComparisonRow] = Field(default_factory=list)
    recommendation: Favors
    rationale: str
    disclaimer: str


# --- Request bodies -------------------------------------------------------
class ClauseExplainRequest(BaseModel):
    contractId: str
    clauseId: str
    mode: ExplainMode = "simple"
    model: Optional[str] = None


class ClauseExplainResponse(BaseModel):
    explanation: str
    mode: ExplainMode


class AskRequest(BaseModel):
    contractId: str
    question: str
    model: Optional[str] = None


class AskResponse(BaseModel):
    answer: str
    citedClauseIds: list[str] = Field(default_factory=list)
    # NOTE: the contract spells this field "groundagey" (sic). We match it exactly.
    groundagey: bool = True


class CompareRequest(BaseModel):
    contractIdA: str
    contractIdB: str
    model: Optional[str] = None


class DemoAnalyzeRequest(BaseModel):
    model: Optional[str] = None


class DemoItem(BaseModel):
    key: str
    name: str
    contractType: str


class OllamaStatus(BaseModel):
    running: bool
    models: list[str] = Field(default_factory=list)
    default: str
