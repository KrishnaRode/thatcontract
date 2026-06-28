"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ApiClientError, deleteAllData, listContracts } from "@/lib/api";
import type { ContractSummary, UiError } from "@/lib/types";
import ErrorMessage from "@/components/ErrorMessage";
import HistoryList from "@/components/HistoryList";

export default function HistoryPage() {
  const [items, setItems] = useState<ContractSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<UiError | null>(null);
  const [confirming, setConfirming] = useState(false);
  const [wiping, setWiping] = useState(false);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    listContracts()
      .then(setItems)
      .catch((err) =>
        setError(
          err instanceof ApiClientError
            ? { message: err.message, hint: err.hint }
            : { message: "Couldn't load your history.", hint: "Try again." }
        )
      )
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function wipe() {
    setWiping(true);
    try {
      await deleteAllData();
      setItems([]);
      setConfirming(false);
    } catch (err) {
      setError(
        err instanceof ApiClientError
          ? { message: err.message, hint: err.hint }
          : { message: "Couldn't delete your data.", hint: "Try again." }
      );
    } finally {
      setWiping(false);
    }
  }

  return (
    <main className="mx-auto w-full max-w-[760px] px-5 py-14 sm:py-16">
      <header className="animate-rise flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-text sm:text-4xl">
            History
          </h1>
          <p className="mt-2 text-text-muted">
            Everything you&apos;ve analyzed — stored only on this machine.
          </p>
        </div>
        {items.length > 0 && (
          <button
            type="button"
            onClick={() => setConfirming(true)}
            className="rounded-lg border border-attention/30 bg-attention/5 px-3.5 py-2 text-sm font-medium text-attention transition-colors hover:bg-attention/10"
          >
            Delete Everything
          </button>
        )}
      </header>

      {confirming && (
        <div className="animate-rise mt-6 rounded-2xl border border-attention/30 bg-attention/5 p-5">
          <p className="text-sm font-semibold text-text">
            Delete all analyzed contracts?
          </p>
          <p className="mt-1 text-sm text-text-muted">
            This permanently wipes every report stored on this machine. It
            can&apos;t be undone.
          </p>
          <div className="mt-4 flex gap-2">
            <button
              type="button"
              onClick={wipe}
              disabled={wiping}
              className="rounded-lg bg-attention px-4 py-2 text-sm font-semibold text-white transition-transform hover:brightness-110 active:scale-[0.98] disabled:opacity-50"
            >
              {wiping ? "Deleting…" : "Yes, delete everything"}
            </button>
            <button
              type="button"
              onClick={() => setConfirming(false)}
              disabled={wiping}
              className="rounded-lg border border-border bg-panel px-4 py-2 text-sm font-medium text-text transition-colors hover:bg-panel-hover"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      <div className="mt-8">
        {loading && (
          <div className="space-y-3">
            {Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="skeleton h-[68px] w-full" />
            ))}
          </div>
        )}

        {!loading && error && (
          <ErrorMessage
            message={error.message}
            hint={error.hint}
            onRetry={load}
          />
        )}

        {!loading && !error && items.length === 0 && (
          <div className="animate-rise rounded-2xl border border-dashed border-border bg-panel/40 px-6 py-12 text-center">
            <p className="text-sm text-text-muted">
              You haven&apos;t analyzed any contracts yet.
            </p>
            <Link
              href="/analyze"
              className="mt-4 inline-block rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white transition-transform hover:brightness-110 active:scale-[0.98]"
            >
              Analyze your first contract
            </Link>
          </div>
        )}

        {!loading && !error && items.length > 0 && (
          <HistoryList
            items={items}
            onDeleted={(id) =>
              setItems((prev) => prev.filter((c) => c.id !== id))
            }
          />
        )}
      </div>
    </main>
  );
}
