"use client";

import { useState } from "react";
import type { Risk } from "@/lib/types";
import { riskLabel, riskTone } from "@/lib/ui";

/** "Things You Should Notice" — gentle, severity-colored risk cards. */
export default function RiskList({ items }: { items: Risk[] }) {
  if (items.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-panel/40 px-4 py-6 text-center text-sm text-text-muted">
        Nothing here jumped out as concerning. Still worth a careful read.
      </p>
    );
  }

  return (
    <div className="space-y-3">
      {items.map((r) => (
        <RiskCard key={r.id} risk={r} />
      ))}
    </div>
  );
}

function RiskCard({ risk }: { risk: Risk }) {
  const [open, setOpen] = useState(false);
  const tone = riskTone(risk.severity);

  return (
    <div className={`overflow-hidden rounded-xl border ${tone.border} ${tone.bg}`}>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        className="flex w-full items-start gap-3 px-4 py-3.5 text-left"
      >
        <span className={`mt-1 h-2.5 w-2.5 shrink-0 rounded-full ${tone.dot}`} />
        <span className="min-w-0 flex-1">
          <span className="flex flex-wrap items-center gap-2">
            <span className="text-[15px] font-semibold text-text">
              {risk.title}
            </span>
            <span
              className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${tone.border} ${tone.text}`}
            >
              {riskLabel(risk.severity)}
            </span>
            {risk.category && (
              <span className="text-xs text-text-faint">{risk.category}</span>
            )}
          </span>
          <span className="mt-1 block text-sm leading-relaxed text-text-muted">
            {risk.plainEnglish}
          </span>
        </span>
        <Chevron open={open} />
      </button>

      {open && (
        <div className="animate-expand space-y-3 border-t border-border-soft px-4 py-4 text-sm">
          {risk.whyItMatters && (
            <Field label="Why it matters">{risk.whyItMatters}</Field>
          )}
          {risk.example && <Field label="For example">{risk.example}</Field>}
          {risk.negotiationIdea && (
            <Field label="You could ask for">{risk.negotiationIdea}</Field>
          )}
          {risk.saferWording && (
            <Field label="Safer wording">
              <span className="font-mono text-[12.5px] text-text">
                {risk.saferWording}
              </span>
            </Field>
          )}
        </div>
      )}
    </div>
  );
}

function Field({
  label,
  children,
}: {
  label: string;
  children: React.ReactNode;
}) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-text-faint">
        {label}
      </p>
      <p className="mt-1 leading-relaxed text-text-muted">{children}</p>
    </div>
  );
}

function Chevron({ open }: { open: boolean }) {
  return (
    <svg
      className={`mt-1 h-4 w-4 shrink-0 text-text-faint transition-transform ${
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
