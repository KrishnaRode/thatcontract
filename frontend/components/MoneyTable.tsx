import type { Money } from "@/lib/types";
import { riskTone } from "@/lib/ui";

/** Money commitments table — blue financial highlight. */
export default function MoneyTable({ items }: { items: Money[] }) {
  if (items.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-panel/40 px-4 py-6 text-center text-sm text-text-muted">
        No specific money commitments were found in this contract.
      </p>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-financial/30 bg-financial/5">
      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="border-b border-financial/20 text-left text-xs uppercase tracking-wide text-text-faint">
              <th className="px-4 py-3 font-semibold">Amount</th>
              <th className="px-4 py-3 font-semibold">Type</th>
              <th className="px-4 py-3 font-semibold">Frequency</th>
              <th className="px-4 py-3 font-semibold">Clause</th>
              <th className="px-4 py-3 font-semibold">What it means</th>
            </tr>
          </thead>
          <tbody>
            {items.map((m) => {
              const tone = riskTone(m.riskLevel);
              return (
                <tr
                  key={m.id}
                  className="border-b border-border-soft last:border-0 align-top"
                >
                  <td className="whitespace-nowrap px-4 py-3 font-semibold text-financial">
                    {m.amount}
                    {m.currency ? (
                      <span className="ml-1 text-xs font-normal text-text-faint">
                        {m.currency}
                      </span>
                    ) : null}
                  </td>
                  <td className="px-4 py-3 text-text">{m.type}</td>
                  <td className="px-4 py-3 text-text-muted">
                    {m.frequency || "—"}
                  </td>
                  <td className="px-4 py-3">
                    <span className="font-mono text-xs text-text-faint">
                      {m.clauseRef || "—"}
                    </span>
                  </td>
                  <td className="max-w-xs px-4 py-3 text-text-muted">
                    <span
                      className={`mb-1 inline-block h-1.5 w-1.5 rounded-full align-middle ${tone.dot}`}
                    />{" "}
                    {m.plainEnglish}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
