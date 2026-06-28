"use client";

import { reportUrl } from "@/lib/api";
import type { ReportFormat } from "@/lib/types";

const FORMATS: { format: ReportFormat; label: string }[] = [
  { format: "html", label: "HTML" },
  { format: "md", label: "Markdown" },
  { format: "json", label: "JSON" },
];

/** Open/download the report in HTML, Markdown or JSON. */
export default function ExportButtons({ id }: { id: string }) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="text-xs font-medium text-text-faint">Export:</span>
      {FORMATS.map((f) => (
        <a
          key={f.format}
          href={reportUrl(id, f.format)}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 rounded-lg border border-border bg-panel px-3 py-1.5 text-xs font-medium text-text transition-colors hover:bg-panel-hover"
        >
          <DownloadIcon />
          {f.label}
        </a>
      ))}
    </div>
  );
}

function DownloadIcon() {
  return (
    <svg
      className="h-3.5 w-3.5"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M12 4v12M7 11l5 5 5-5" />
      <path d="M5 20h14" />
    </svg>
  );
}
