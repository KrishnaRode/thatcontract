"use client";

import { useState } from "react";
import { ApiClientError, explainClause } from "@/lib/api";
import type { Clause, ExplainMode } from "@/lib/types";
import { riskLabel, riskTone } from "@/lib/ui";

interface ClauseCardProps {
  clause: Clause;
  contractId: string;
  model?: string;
}

const SOURCE_LABEL: Record<Clause["source"], string> = {
  deterministic: "Rule-based",
  ai: "AI",
  hybrid: "Rule-based + AI",
};

const EXPLAIN_BUTTONS: { mode: ExplainMode; label: string }[] = [
  { mode: "simple", label: "Explain Simpler" },
  { mode: "example", label: "Explain With Example" },
  { mode: "story", label: "Explain Like I'm New To This" },
];

/** Expandable clause with full detail + re-explain actions. */
export default function ClauseCard({
  clause,
  contractId,
  model,
}: ClauseCardProps) {
  const [open, setOpen] = useState(false);
  const tone = riskTone(clause.riskLevel);

  const [reExplain, setReExplain] = useState<string | null>(null);
  const [reMode, setReMode] = useState<ExplainMode | null>(null);
  const [busy, setBusy] = useState<ExplainMode | null>(null);
  const [explainError, setExplainError] = useState<string | null>(null);

  async function handleExplain(mode: ExplainMode) {
    setBusy(mode);
    setExplainError(null);
    try {
      const res = await explainClause({
        contractId,
        clauseId: clause.id,
        mode,
        model,
      });
      setReExplain(res.explanation);
      setReMode(res.mode);
    } catch (err) {
      setExplainError(
        err instanceof ApiClientError
          ? err.message
          : "Couldn't fetch that explanation. Try again."
      );
    } finally {
      setBusy(null);
    }
  }

  return (
    <div
      className={`overflow-hidden rounded-xl border bg-panel/50 ${tone.border}`}
    >
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        className="flex w-full items-start gap-3 px-4 py-4 text-left transition-colors hover:bg-panel/80"
      >
        <span className={`mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full ${tone.dot}`} />
        <span className="min-w-0 flex-1">
          <span className="flex flex-wrap items-center gap-2">
            <span className="text-[15px] font-semibold text-text">
              {clause.title}
            </span>
            <span className="rounded-full border border-border px-2 py-0.5 text-[11px] text-text-faint">
              {clause.category}
            </span>
            <span
              className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${tone.border} ${tone.text}`}
            >
              {riskLabel(clause.riskLevel)}
            </span>
          </span>
          {!open && (
            <span className="mt-1 block truncate text-sm text-text-muted">
              {clause.plainExplanation}
            </span>
          )}
        </span>
        <Chevron open={open} />
      </button>

      {open && (
        <div className="animate-expand border-t border-border-soft px-4 py-5">
          {/* Original text */}
          {clause.originalText && (
            <blockquote className="mb-5 rounded-lg border-l-2 border-border bg-bg-soft px-4 py-3 font-mono text-[12.5px] leading-relaxed text-text-muted">
              {clause.originalText}
            </blockquote>
          )}

          <div className="space-y-4 text-sm">
            <Field label="In plain English">{clause.plainExplanation}</Field>
            <Field label="Why this exists">{clause.whyExists}</Field>
            <Field label="What it means for you">{clause.whatItMeans}</Field>
            {clause.exampleScenario && (
              <Field label="For example">{clause.exampleScenario}</Field>
            )}
            {clause.potentialRisk && (
              <Field label="Potential risk" tone={tone.text}>
                {clause.potentialRisk}
              </Field>
            )}
            {clause.negotiationSuggestion && (
              <Field label="You could negotiate">
                {clause.negotiationSuggestion}
              </Field>
            )}
            {clause.ifIgnored && (
              <Field label="If you ignore it">{clause.ifIgnored}</Field>
            )}
            {clause.relatedClauseIds.length > 0 && (
              <Field label="Related clauses">
                <span className="font-mono text-xs text-text-faint">
                  {clause.relatedClauseIds.join(", ")}
                </span>
              </Field>
            )}
          </div>

          {/* Re-explain actions */}
          <div className="mt-5 flex flex-wrap gap-2">
            {EXPLAIN_BUTTONS.map((b) => (
              <button
                key={b.mode}
                type="button"
                disabled={busy !== null}
                onClick={() => handleExplain(b.mode)}
                className="inline-flex items-center gap-2 rounded-lg border border-border bg-panel px-3 py-1.5 text-xs font-medium text-text transition-colors hover:bg-panel-hover disabled:opacity-50"
              >
                {busy === b.mode && <Spinner />}
                {b.label}
              </button>
            ))}
          </div>

          {explainError && (
            <p className="mt-3 text-xs text-attention">{explainError}</p>
          )}

          {reExplain && (
            <div className="animate-rise mt-4 rounded-lg border border-accent/30 bg-accent/5 p-4">
              <p className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-accent">
                {reMode === "story"
                  ? "Explained simply"
                  : reMode === "example"
                    ? "With an example"
                    : "Simpler explanation"}
              </p>
              <p className="text-sm leading-relaxed text-text">{reExplain}</p>
            </div>
          )}

          {/* Meta footer */}
          <div className="mt-5 flex flex-wrap items-center gap-x-4 gap-y-1 text-[11px] text-text-faint">
            <span>Source: {SOURCE_LABEL[clause.source]}</span>
            <span>Confidence: {Math.round(clause.confidence * 100)}%</span>
          </div>
        </div>
      )}
    </div>
  );
}

function Field({
  label,
  children,
  tone,
}: {
  label: string;
  children: React.ReactNode;
  tone?: string;
}) {
  return (
    <div>
      <p
        className={`text-xs font-semibold uppercase tracking-wide ${
          tone ?? "text-text-faint"
        }`}
      >
        {label}
      </p>
      <p className="mt-1 leading-relaxed text-text-muted">{children}</p>
    </div>
  );
}

function Chevron({ open }: { open: boolean }) {
  return (
    <svg
      className={`mt-1.5 h-4 w-4 shrink-0 text-text-faint transition-transform ${
        open ? "rotate-180" : ""
      }`}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="m6 9 6 6 6-6" />
    </svg>
  );
}

function Spinner() {
  return (
    <svg
      className="h-3.5 w-3.5 animate-spin"
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden="true"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 0 1 8-8V0C5.4 0 0 5.4 0 12h4z"
      />
    </svg>
  );
}
