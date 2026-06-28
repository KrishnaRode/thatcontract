import type { ComparisonReport, Favors } from "@/lib/types";

function favorTone(favors: Favors): string {
  if (favors === "a") return "text-financial";
  if (favors === "b") return "text-deadline";
  return "text-text-muted";
}

function favorLabel(favors: Favors, a: string, b: string): string {
  if (favors === "a") return a;
  if (favors === "b") return b;
  return "Even";
}

/** Side-by-side comparison table with favors highlighting + recommendation. */
export default function CompareTable({
  report,
}: {
  report: ComparisonReport;
}) {
  const nameA = report.a.fileName;
  const nameB = report.b.fileName;
  const recLabel = favorLabel(report.recommendation, nameA, nameB);

  return (
    <div className="space-y-6">
      {/* Recommendation banner */}
      <div className="animate-rise rounded-2xl border border-accent/30 bg-accent/5 p-5">
        <p className="text-xs font-semibold uppercase tracking-wide text-accent">
          Recommendation
        </p>
        <p className="mt-1 text-lg font-semibold text-text">
          {report.recommendation === "equal"
            ? "These are roughly even."
            : `On balance, this one favors you: ${recLabel}`}
        </p>
        <p className="mt-2 text-sm leading-relaxed text-text-muted">
          {report.rationale}
        </p>
      </div>

      {/* Table */}
      <div className="overflow-hidden rounded-2xl border border-border">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="border-b border-border bg-panel text-left">
                <th className="px-4 py-3 font-semibold text-text-faint">
                  Dimension
                </th>
                <th className="px-4 py-3 font-semibold text-financial">
                  {nameA}
                  <span className="ml-1 block text-xs font-normal text-text-faint">
                    {report.a.contractType}
                  </span>
                </th>
                <th className="px-4 py-3 font-semibold text-deadline">
                  {nameB}
                  <span className="ml-1 block text-xs font-normal text-text-faint">
                    {report.b.contractType}
                  </span>
                </th>
                <th className="px-4 py-3 font-semibold text-text-faint">
                  Favors
                </th>
              </tr>
            </thead>
            <tbody>
              {report.rows.map((row, i) => (
                <tr
                  key={`${row.dimension}-${i}`}
                  className="border-b border-border-soft align-top last:border-0"
                >
                  <td className="px-4 py-3 font-medium text-text">
                    {row.dimension}
                    {row.note && (
                      <span className="mt-1 block text-xs font-normal text-text-faint">
                        {row.note}
                      </span>
                    )}
                  </td>
                  <td
                    className={`px-4 py-3 ${
                      row.favors === "a"
                        ? "bg-financial/5 font-medium text-text"
                        : "text-text-muted"
                    }`}
                  >
                    {row.a}
                  </td>
                  <td
                    className={`px-4 py-3 ${
                      row.favors === "b"
                        ? "bg-deadline/5 font-medium text-text"
                        : "text-text-muted"
                    }`}
                  >
                    {row.b}
                  </td>
                  <td className={`px-4 py-3 font-medium ${favorTone(row.favors)}`}>
                    {favorLabel(row.favors, "A", "B")}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
