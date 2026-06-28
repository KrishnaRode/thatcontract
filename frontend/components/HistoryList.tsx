"use client";

import { useState } from "react";
import Link from "next/link";
import { deleteContract } from "@/lib/api";
import type { ContractSummary } from "@/lib/types";
import { formatDate, healthStyle } from "@/lib/ui";

interface HistoryListProps {
  items: ContractSummary[];
  onDeleted: (id: string) => void;
}

/** List of previously analyzed contracts — open or delete each. */
export default function HistoryList({ items, onDeleted }: HistoryListProps) {
  const [deleting, setDeleting] = useState<string | null>(null);

  async function remove(id: string) {
    setDeleting(id);
    try {
      await deleteContract(id);
      onDeleted(id);
    } catch {
      /* keep the row; a transient failure shouldn't lose state */
    } finally {
      setDeleting(null);
    }
  }

  return (
    <ul className="space-y-3">
      {items.map((c) => {
        const s = healthStyle(c.health);
        return (
          <li
            key={c.id}
            className="group flex items-center gap-4 rounded-2xl border border-border bg-panel/50 p-4 transition-colors hover:bg-panel"
          >
            <span
              className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border ${s.bg} ${s.border}`}
              title={s.label}
              aria-label={s.label}
            >
              {s.emoji}
            </span>
            <Link href={`/report/${c.id}`} className="min-w-0 flex-1">
              <p className="truncate text-[15px] font-semibold text-text group-hover:text-accent">
                {c.fileName}
              </p>
              <p className="mt-0.5 flex flex-wrap items-center gap-x-2 text-xs text-text-faint">
                <span>{c.contractType}</span>
                <span>·</span>
                <span>{formatDate(c.createdAt)}</span>
              </p>
            </Link>
            <Link
              href={`/report/${c.id}`}
              className="hidden rounded-lg border border-border bg-panel px-3 py-1.5 text-xs font-medium text-text transition-colors hover:bg-panel-hover sm:inline-flex"
            >
              Open
            </Link>
            <button
              type="button"
              onClick={() => remove(c.id)}
              disabled={deleting === c.id}
              aria-label={`Delete ${c.fileName}`}
              className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-border text-text-faint transition-colors hover:border-attention/40 hover:bg-attention/5 hover:text-attention disabled:opacity-50"
            >
              <TrashIcon />
            </button>
          </li>
        );
      })}
    </ul>
  );
}

function TrashIcon() {
  return (
    <svg
      className="h-4 w-4"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M3 6h18M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
    </svg>
  );
}
