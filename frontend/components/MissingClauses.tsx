import type { MissingClause } from "@/lib/types";

/** What's typically expected for this contract type but isn't present. */
export default function MissingClauses({ items }: { items: MissingClause[] }) {
  if (items.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-panel/40 px-4 py-6 text-center text-sm text-text-muted">
        Nothing obviously missing for this type of contract.
      </p>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
      {items.map((m, i) => (
        <div
          key={`${m.category}-${i}`}
          className="rounded-xl border border-review/30 bg-review/5 p-4"
        >
          <div className="flex items-center gap-2">
            <svg
              className="h-4 w-4 shrink-0 text-review"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <circle cx="12" cy="12" r="10" />
              <path d="M12 8v4M12 16h.01" />
            </svg>
            <p className="text-sm font-semibold text-text">{m.label}</p>
          </div>
          {m.category && (
            <p className="mt-0.5 pl-6 text-xs uppercase tracking-wide text-text-faint">
              {m.category}
            </p>
          )}
          <p className="mt-2 pl-6 text-sm leading-relaxed text-text-muted">
            {m.whyExpected}
          </p>
        </div>
      ))}
    </div>
  );
}
