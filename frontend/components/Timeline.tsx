import type { Deadline } from "@/lib/types";

/** Vertical timeline of deadlines — purple deadline highlight. */
export default function Timeline({ items }: { items: Deadline[] }) {
  if (items.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-panel/40 px-4 py-6 text-center text-sm text-text-muted">
        No specific dates or deadlines were found.
      </p>
    );
  }

  return (
    <ol className="relative ml-2 border-l-2 border-deadline/30">
      {items.map((d) => (
        <li key={d.id} className="relative ml-6 pb-7 last:pb-0">
          <span className="absolute -left-[1.95rem] top-1 flex h-4 w-4 items-center justify-center rounded-full border-2 border-deadline bg-bg">
            <span className="h-1.5 w-1.5 rounded-full bg-deadline" />
          </span>
          <div className="rounded-xl border border-deadline/25 bg-deadline/5 p-4">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <p className="text-sm font-semibold text-text">{d.label}</p>
              <p className="text-sm font-semibold text-deadline">{d.when}</p>
            </div>
            {d.type && (
              <p className="mt-0.5 text-xs uppercase tracking-wide text-text-faint">
                {d.type}
              </p>
            )}
            <p className="mt-2 text-sm leading-relaxed text-text-muted">
              {d.plainEnglish}
            </p>
            {d.clauseRef && (
              <p className="mt-2 font-mono text-xs text-text-faint">
                {d.clauseRef}
              </p>
            )}
          </div>
        </li>
      ))}
    </ol>
  );
}
