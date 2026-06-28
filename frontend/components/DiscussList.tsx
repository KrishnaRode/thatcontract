/** "Things Worth Discussing" — collaborative negotiation prompts. */
export default function DiscussList({ items }: { items: string[] }) {
  if (items.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-panel/40 px-4 py-6 text-center text-sm text-text-muted">
        No specific talking points surfaced — but it never hurts to ask
        questions before you sign.
      </p>
    );
  }

  return (
    <ul className="space-y-2.5">
      {items.map((item, i) => (
        <li
          key={i}
          className="flex items-start gap-3 rounded-xl border border-border bg-panel/50 p-4"
        >
          <span className="mt-0.5 inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-accent/15 text-xs font-semibold text-accent">
            {i + 1}
          </span>
          <p className="text-sm leading-relaxed text-text">{item}</p>
        </li>
      ))}
    </ul>
  );
}
