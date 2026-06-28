"use client";

import { use, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ApiClientError, getContract } from "@/lib/api";
import type { ContractReport, UiError } from "@/lib/types";
import AskChat from "@/components/AskChat";
import ClauseExplorer from "@/components/ClauseExplorer";
import Disclaimer from "@/components/Disclaimer";
import DiscussList from "@/components/DiscussList";
import ErrorMessage from "@/components/ErrorMessage";
import ExportButtons from "@/components/ExportButtons";
import HealthBadge from "@/components/HealthBadge";
import MissingClauses from "@/components/MissingClauses";
import MoneyTable from "@/components/MoneyTable";
import ReportSection from "@/components/ReportSection";
import RiskList from "@/components/RiskList";
import Timeline from "@/components/Timeline";

export default function ReportPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const [report, setReport] = useState<ContractReport | null>(null);
  const [error, setError] = useState<UiError | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    getContract(id)
      .then(setReport)
      .catch((err) =>
        setError(
          err instanceof ApiClientError
            ? { message: err.message, hint: err.hint }
            : { message: "Couldn't load this report.", hint: "Try again." }
        )
      )
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) return <ReportSkeleton />;

  if (error || !report) {
    return (
      <main className="mx-auto w-full max-w-[900px] px-5 py-14 sm:py-20">
        <ErrorMessage
          message={error?.message ?? "Report not found."}
          hint={error?.hint}
          onRetry={load}
        />
        <Link
          href="/history"
          className="mt-4 inline-block text-sm font-medium text-accent hover:underline"
        >
          ← Back to history
        </Link>
      </main>
    );
  }

  const c = report.counts;

  return (
    <main className="mx-auto w-full max-w-[900px] px-5 py-12 sm:py-16">
      {/* Header */}
      <header className="animate-rise">
        <p className="text-sm font-medium uppercase tracking-[0.14em] text-text-faint">
          Your Contract Report
        </p>
        <div className="mt-2 flex flex-wrap items-center justify-between gap-4">
          <h1 className="text-2xl font-bold tracking-tight text-text sm:text-3xl">
            {report.fileName}
          </h1>
          <HealthBadge health={report.health} />
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-text-muted">
          <span>{report.contractType}</span>
          <Dot />
          <span>{report.pageCount} pages</span>
          <Dot />
          <span>{report.readingTimeMin} min read</span>
          <Dot />
          <span className="font-mono text-xs text-text-faint">
            {report.model}
          </span>
        </div>

        <p className="mt-5 max-w-2xl text-[15px] leading-relaxed text-text">
          {report.summary}
        </p>

        {/* Stat counts */}
        <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-5">
          <Stat label="Clauses" value={c.clauses} accent="text-text" />
          <Stat label="Risks" value={c.risks} accent="text-attention" />
          <Stat
            label="Opportunities"
            value={c.opportunities}
            accent="text-standard"
          />
          <Stat label="Money items" value={c.money} accent="text-financial" />
          <Stat label="Deadlines" value={c.deadlines} accent="text-deadline" />
        </div>

        <div className="mt-6 flex flex-wrap items-center justify-between gap-3">
          <ExportButtons id={report.id} />
          <Link
            href={`/compare?a=${report.id}`}
            className="text-sm font-medium text-accent hover:underline"
          >
            Compare with another →
          </Link>
        </div>
      </header>

      <div className="mt-12 space-y-14">
        {/* Things to notice (quick gentle nudges) */}
        {report.thingsToNotice.length > 0 && (
          <ReportSection title="Things You Should Notice" accent="text-review">
            <ul className="space-y-2.5">
              {report.thingsToNotice.map((t, i) => (
                <li
                  key={i}
                  className="flex items-start gap-3 rounded-xl border border-review/25 bg-review/5 p-4 text-sm text-text"
                >
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-review" />
                  {t}
                </li>
              ))}
            </ul>
          </ReportSection>
        )}

        {/* Clause Explorer */}
        <ReportSection
          title="Clause Explorer"
          count={c.clauses}
          lead="Every clause in plain English. Tap one to see why it exists, what it means, and how to talk about it."
        >
          <ClauseExplorer
            clauses={report.clauses}
            contractId={report.id}
            model={report.model}
          />
        </ReportSection>

        {/* Risks */}
        <ReportSection
          title="Risks Worth A Look"
          count={c.risks}
          accent="text-attention"
          lead="Gentle flags on the terms most people skim past."
        >
          <RiskList items={report.risks} />
        </ReportSection>

        {/* Money */}
        <ReportSection
          title="Money Extraction"
          count={c.money}
          accent="text-financial"
          lead="Every fee, payment and penalty pulled into one place."
        >
          <MoneyTable items={report.money} />
        </ReportSection>

        {/* Timeline */}
        <ReportSection
          title="Timeline"
          count={c.deadlines}
          accent="text-deadline"
          lead="The dates and timeframes you'll need to keep an eye on."
        >
          <Timeline items={report.deadlines} />
        </ReportSection>

        {/* Missing clauses */}
        <ReportSection
          title="Missing Clauses"
          count={report.missingClauses.length}
          lead="What's typically expected for this kind of contract but isn't here."
        >
          <MissingClauses items={report.missingClauses} />
        </ReportSection>

        {/* Things worth discussing */}
        <ReportSection
          title="Things Worth Discussing"
          count={report.thingsWorthDiscussing.length}
          accent="text-standard"
          lead="Collaborative talking points to raise before you sign."
        >
          <DiscussList items={report.thingsWorthDiscussing} />
        </ReportSection>

        {/* Ask */}
        <ReportSection
          title="Ask ThatContract"
          lead="Questions about this contract? Ask away — answers come straight from its clauses."
        >
          <AskChat contractId={report.id} model={report.model} />
        </ReportSection>
      </div>

      <div className="mt-12 border-t border-border-soft pt-6">
        <Disclaimer text={report.disclaimer || undefined} />
      </div>
    </main>
  );
}

function Stat({
  label,
  value,
  accent,
}: {
  label: string;
  value: number;
  accent: string;
}) {
  return (
    <div className="rounded-xl border border-border bg-panel/50 px-4 py-3">
      <p className={`text-2xl font-bold tracking-tight ${accent}`}>{value}</p>
      <p className="mt-0.5 text-xs text-text-faint">{label}</p>
    </div>
  );
}

function Dot() {
  return <span className="text-text-faint">·</span>;
}

function ReportSkeleton() {
  return (
    <main className="mx-auto w-full max-w-[900px] px-5 py-12 sm:py-16">
      <div className="skeleton h-4 w-40" />
      <div className="skeleton mt-3 h-9 w-2/3" />
      <div className="skeleton mt-4 h-4 w-1/2" />
      <div className="skeleton mt-5 h-20 w-full" />
      <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-5">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="skeleton h-16 w-full" />
        ))}
      </div>
      <div className="mt-12 space-y-4">
        <div className="skeleton h-24 w-full" />
        <div className="skeleton h-24 w-full" />
        <div className="skeleton h-24 w-full" />
      </div>
    </main>
  );
}
