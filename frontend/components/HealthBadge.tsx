import type { Health } from "@/lib/types";
import { healthStyle } from "@/lib/ui";

/** Big overall-health pill at the top of the report. */
export default function HealthBadge({ health }: { health: Health }) {
  const s = healthStyle(health);
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-4 py-1.5 text-sm font-semibold ${s.bg} ${s.border} ${s.text}`}
    >
      <span aria-hidden="true">{s.emoji}</span>
      {s.label}
    </span>
  );
}
