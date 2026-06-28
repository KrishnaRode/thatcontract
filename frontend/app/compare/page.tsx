"use client";

import { Suspense, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  ApiClientError,
  compare,
  listContracts,
} from "@/lib/api";
import type {
  ComparisonReport,
  ContractSummary,
  UiError,
} from "@/lib/types";
import CompareTable from "@/components/CompareTable";
import Disclaimer from "@/components/Disclaimer";
import ErrorMessage from "@/components/ErrorMessage";
import { healthStyle } from "@/lib/ui";

function CompareInner() {
  const params = useSearchParams();
  const [contracts, setContracts] = useState<ContractSummary[]>([]);
  const [listError, setListError] = useState<UiError | null>(null);
  const [a, setA] = useState(params.get("a") ?? "");
  const [b, setB] = useState("");
  const [result, setResult] = useState<ComparisonReport | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<UiError | null>(null);

  const loadList = useCallback(() => {
    setListError(null);
    listContracts()
      .then(setContracts)
      .catch((err) =>
        setListError(
          err instanceof ApiClientError
            ? { message: err.message, hint: err.hint }
            : { message: "Couldn't load your contracts." }
        )
      );
  }, []);

  useEffect(() => {
    loadList();
  }, [loadList]);

  const run = useCallback(async () => {
    if (!a || !b || a === b) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const res = await compare({ contractIdA: a, contractIdB: b });
      setResult(res);
    } catch (err) {
      setError(
        err instanceof ApiClientError
          ? { message: err.message, hint: err.hint }
          : { message: "Couldn't compare these contracts.", hint: "Try again." }
      );
    } finally {
      setBusy(false);
    }
  }, [a, b]);

  const enoughContracts = contracts.length >= 2;

  return (
    <main className="mx-auto w-full max-w-[900px] px-5 py-14 sm:py-16">
      <header className="animate-rise">
        <h1 className="text-3xl font-bold tracking-tight text-text sm:text-4xl">
          Compare contracts
        </h1>
        <p className="mt-2 text-text-muted">
          Put two analyzed contracts side by side and see which terms favor you.
        </p>
      </header>

      {listError && (
        <div className="mt-6">
          <ErrorMessage
            message={listError.message}
            hint={listError.hint}
            onRetry={loadList}
          />
        </div>
      )}

      {!listError && !enoughContracts && (
        <div className="animate-rise mt-8 rounded-2xl border border-dashed border-border bg-panel/40 px-6 py-10 text-center">
          <p className="text-sm text-text-muted">
            You need at least two analyzed contracts to compare.
          </p>
          <Link
            href="/analyze"
            className="mt-4 inline-block rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white transition-transform hover:brightness-110 active:scale-[0.98]"
          >
            Analyze a contract
          </Link>
        </div>
      )}

      {enoughContracts && (
        <section className="animate-rise mt-8 rounded-2xl border border-border bg-panel/50 p-6">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <ContractPicker
              label="First contract"
              value={a}
              onChange={setA}
              contracts={contracts}
              exclude={b}
            />
            <ContractPicker
              label="Second contract"
              value={b}
              onChange={setB}
              contracts={contracts}
              exclude={a}
            />
          </div>
          <button
            type="button"
            onClick={run}
            disabled={!a || !b || a === b || busy}
            className="mt-5 inline-flex items-center gap-2 rounded-xl bg-accent px-6 py-2.5 text-sm font-semibold text-white shadow-[0_0_28px_-8px_var(--color-accent-soft)] transition-transform hover:brightness-110 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-50 disabled:shadow-none"
          >
            {busy ? "Comparing…" : "Compare"}
          </button>
          {a && b && a === b && (
            <p className="mt-3 text-xs text-review">
              Pick two different contracts.
            </p>
          )}
        </section>
      )}

      {busy && (
        <div className="mt-8 space-y-3">
          <div className="skeleton h-24 w-full" />
          <div className="skeleton h-48 w-full" />
        </div>
      )}

      {error && (
        <div className="mt-8">
          <ErrorMessage
            message={error.message}
            hint={error.hint}
            onRetry={run}
          />
        </div>
      )}

      {result && !busy && (
        <div className="mt-8">
          <CompareTable report={result} />
          <div className="mt-6 border-t border-border-soft pt-6">
            <Disclaimer text={result.disclaimer || undefined} />
          </div>
        </div>
      )}
    </main>
  );
}

function ContractPicker({
  label,
  value,
  onChange,
  contracts,
  exclude,
}: {
  label: string;
  value: string;
  onChange: (id: string) => void;
  contracts: ContractSummary[];
  exclude: string;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <label className="text-xs font-medium text-text-faint">{label}</label>
      <div className="relative">
        <select
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className="w-full appearance-none rounded-lg border border-border bg-panel py-2.5 pl-3 pr-9 text-sm text-text transition-colors hover:bg-panel-hover focus:border-accent focus:outline-none"
        >
          <option value="">Choose a contract…</option>
          {contracts.map((c) => (
            <option key={c.id} value={c.id} disabled={c.id === exclude}>
              {healthStyle(c.health).emoji} {c.fileName} — {c.contractType}
            </option>
          ))}
        </select>
        <svg
          className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-faint"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <path d="m6 9 6 6 6-6" />
        </svg>
      </div>
    </div>
  );
}

export default function ComparePage() {
  return (
    <Suspense
      fallback={
        <main className="mx-auto w-full max-w-[900px] px-5 py-20">
          <div className="skeleton h-40 w-full" />
        </main>
      }
    >
      <CompareInner />
    </Suspense>
  );
}
