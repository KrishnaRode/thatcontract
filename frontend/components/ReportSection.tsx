/** A titled report section with an optional count badge + lead text. */
export default function ReportSection({
  id,
  title,
  count,
  lead,
  accent = "text-text-faint",
  children,
}: {
  id?: string;
  title: string;
  count?: number;
  lead?: string;
  accent?: string;
  children: React.ReactNode;
}) {
  return (
    <section id={id} className="animate-rise scroll-mt-20">
      <div className="mb-4 flex items-baseline gap-3">
        <h2 className={`text-sm font-semibold uppercase tracking-[0.14em] ${accent}`}>
          {title}
        </h2>
        {typeof count === "number" && (
          <span className="rounded-full bg-panel px-2 py-0.5 text-xs font-medium text-text-muted">
            {count}
          </span>
        )}
      </div>
      {lead && <p className="mb-4 max-w-2xl text-sm text-text-muted">{lead}</p>}
      {children}
    </section>
  );
}
