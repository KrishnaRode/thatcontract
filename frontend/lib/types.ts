/**
 * Types mirroring the authoritative API_CONTRACT.md exactly.
 * Field names, enums and paths MUST match the backend.
 */

export type Health = "standard" | "attention" | "high_risk";
export type RiskLevel = "standard" | "review" | "attention";
export type Source = "deterministic" | "ai" | "hybrid";
export type ExplainMode = "simple" | "story" | "example" | "bullets";
export type Favors = "a" | "b" | "equal";

export interface Counts {
  clauses: number;
  risks: number;
  opportunities: number;
  money: number;
  deadlines: number;
}

export interface Clause {
  id: string;
  category: string;
  title: string;
  originalText: string;
  plainExplanation: string;
  whyExists: string;
  whatItMeans: string;
  exampleScenario: string;
  potentialRisk: string;
  negotiationSuggestion: string;
  ifIgnored: string;
  relatedClauseIds: string[];
  riskLevel: RiskLevel;
  confidence: number; // 0..1
  source: Source;
}

export interface Risk {
  id: string;
  title: string;
  severity: RiskLevel;
  category: string;
  plainEnglish: string;
  whyItMatters: string;
  example: string;
  negotiationIdea: string;
  saferWording: string;
  clauseId: string | null;
}

export interface Money {
  id: string;
  type: string;
  amount: string;
  currency: string;
  frequency: string;
  clauseRef: string;
  riskLevel: RiskLevel;
  plainEnglish: string;
}

export interface Deadline {
  id: string;
  type: string;
  label: string;
  when: string;
  clauseRef: string;
  plainEnglish: string;
}

export interface MissingClause {
  category: string;
  label: string;
  whyExpected: string;
}

export interface ContractReport {
  id: string;
  fileName: string;
  contractType: string;
  pageCount: number;
  createdAt: string;
  model: string;
  health: Health;
  summary: string;
  readingTimeMin: number;
  counts: Counts;
  clauses: Clause[];
  risks: Risk[];
  money: Money[];
  deadlines: Deadline[];
  missingClauses: MissingClause[];
  thingsWorthDiscussing: string[];
  thingsToNotice: string[];
  disclaimer: string;
}

/** Summary row returned by GET /api/contracts */
export interface ContractSummary {
  id: string;
  fileName: string;
  contractType: string;
  health: Health;
  createdAt: string;
}

export interface OllamaStatus {
  running: boolean;
  models: string[];
  default: string;
}

export interface ClauseExplainRequest {
  contractId: string;
  clauseId: string;
  mode: ExplainMode;
  model?: string;
}

export interface ClauseExplainResponse {
  explanation: string;
  mode: ExplainMode;
}

export interface AskRequest {
  contractId: string;
  question: string;
  model?: string;
}

export interface AskResponse {
  answer: string;
  citedClauseIds: string[];
  groundagey: boolean;
}

export interface CompareRequest {
  contractIdA: string;
  contractIdB: string;
  model?: string;
}

export interface ComparisonParty {
  id: string;
  fileName: string;
  contractType: string;
}

export interface ComparisonRow {
  dimension: string;
  a: string;
  b: string;
  favors: Favors;
  note: string;
}

export interface ComparisonReport {
  a: ComparisonParty;
  b: ComparisonParty;
  rows: ComparisonRow[];
  recommendation: Favors;
  rationale: string;
  disclaimer: string;
}

export interface DemoSample {
  key: string;
  name: string;
  contractType: string;
}

/** Error envelope: { "error": string, "hint"?: string } */
export interface ApiError {
  error: string;
  hint?: string;
}

/** Friendly shape used throughout the UI for surfacing failures. */
export interface UiError {
  message: string;
  hint?: string;
}

export type ReportFormat = "html" | "md" | "json";
