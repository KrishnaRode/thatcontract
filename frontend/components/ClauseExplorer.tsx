"use client";

import { useMemo, useState } from "react";
import type { Clause } from "@/lib/types";
import ClauseCard from "@/components/ClauseCard";

interface ClauseExplorerProps {
  clauses: Clause[];
  contractId: string;
  model?: string;
}

const ALL = "All";

/** Clause Explorer — category filter + expandable clause cards. */
export default function ClauseExplorer({
  clauses,
  contractId,
  model,
}: ClauseExplorerProps) {
  const categories = useMemo(() => {
    const set = new Set<string>();
    clauses.forEach((c) => c.category && set.add(c.category));
    return [ALL, ...Array.from(set).sort()];
  }, [clauses]);

  const [active, setActive] = useState(ALL);

  const filtered =
    active === ALL ? clauses : clauses.filter((c) => c.category === active);

  if (clauses.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-panel/40 px-4 py-6 text-center text-sm text-text-muted">
        No clauses were extracted from this document.
      </p>
    );
  }

  return (
    <div>
      {categories.length > 2 && (
        <div className="mb-4 flex flex-wrap gap-2">
          {categories.map((c) => (
            <button
              key={c}
              type="button"
              onClick={() => setActive(c)}
              className={`rounded-full border px-3 py-1.5 text-xs font-medium transition-colors ${
                active === c
                  ? "border-accent bg-accent/10 text-accent"
                  : "border-border bg-panel text-text-muted hover:bg-panel-hover hover:text-text"
              }`}
            >
              {c}
            </button>
          ))}
        </div>
      )}
      <div className="space-y-3">
        {filtered.map((clause) => (
          <ClauseCard
            key={clause.id}
            clause={clause}
            contractId={contractId}
            model={model}
          />
        ))}
      </div>
    </div>
  );
}
