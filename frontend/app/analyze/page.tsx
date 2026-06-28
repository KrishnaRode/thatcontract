"use client";

import { Suspense, useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  analyze,
  analyzeDemo,
  ApiClientError,
  listDemos,
} from "@/lib/api";
import type { DemoSample, OllamaStatus, UiError } from "@/lib/types";
import Disclaimer from "@/components/Disclaimer";
import ErrorMessage from "@/components/ErrorMessage";
import FileDropzone from "@/components/FileDropzone";
import ModelSelect from "@/components/ModelSelect";
import ProgressLines from "@/components/ProgressLines";

type Status = "idle" | "loading" | "error";

function AnalyzeInner() {
  const router = useRouter();
  const params = useSearchParams();
  const wantsDemo = params.get("demo") === "1";

  const [file, setFile] = useState<File | null>(null);
  const [model, setModel] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [error, setError] = useState<UiError | null>(null);
  const [ollamaDown, setOllamaDown] = useState(false);
  const [demos, setDemos] = useState<DemoSample[]>([]);
  const [pendingName, setPendingName] = useState<string>();

  useEffect(() => {
    listDemos()
      .then(setDemos)
      .catch(() => setDemos([]));
  }, []);

  const handleStatus = useCallback(
    (s: OllamaStatus | null) => {
      setOllamaDown(s ? !s.running : true);
    },
    []
  );

  const goAnalyze = useCallback(async () => {
    if (!file) return;
    setStatus("loading");
    setError(null);
    setPendingName(file.name);
    try {
      const report = await analyze(file, model || undefined);
      router.push(`/report/${report.id}`);
    } catch (err) {
      setError(toUiError(err));
      setStatus("error");
    }
  }, [file, model, router]);

  const runDemo = useCallback(
    async (key: string, name: string) => {
      setStatus("loading");
      setError(null);
      setPendingName(name);
      try {
        const report = await analyzeDemo(key, model || undefined);
        router.push(`/report/${report.id}`);
      } catch (err) {
        setError(toUiError(err));
        setStatus("error");
      }
    },
    [model, router]
  );

  if (status === "loading") {
    return (
      <main className="mx-auto w-full max-w-[760px] px-5 py-14 sm:py-20">
        <PageHeading />
        <div className="mt-8">
          <ProgressLines fileName={pendingName} />
        </div>
      </main>
    );
  }

  return (
    <main className="mx-auto w-full max-w-[760px] px-5 py-14 sm:py-20">
      <PageHeading />

      {ollamaDown && (
        <div className="animate-rise mt-6">
          <ErrorMessage
            message="ThatContract needs Ollama running locally."
            hint="Start it using: ollama serve"
          />
        </div>
      )}

      <section className="animate-rise mt-8 rounded-2xl border border-border bg-panel/50 p-6">
        <FileDropzone file={file} onFile={setFile} />

        <div className="mt-5 flex flex-wrap items-end gap-4">
          <div className="min-w-[200px] flex-1">
            <ModelSelect
              value={model}
              onChange={setModel}
              onStatus={handleStatus}
            />
          </div>
          <button
            type="button"
            onClick={goAnalyze}
            disabled={!file}
            className="inline-flex items-center gap-2 rounded-xl bg-accent px-6 py-2.5 text-sm font-semibold text-white shadow-[0_0_28px_-8px_var(--color-accent-soft)] transition-transform hover:brightness-110 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-50 disabled:shadow-none"
          >
            Understand this contract
          </button>
        </div>
      </section>

      {status === "error" && error && (
        <div className="mt-6">
          <ErrorMessage
            message={error.message}
            hint={error.hint}
            onRetry={file ? goAnalyze : undefined}
          />
        </div>
      )}

      {/* Demo */}
      <section className="animate-rise mt-8 rounded-2xl border border-dashed border-border bg-panel/30 p-6">
        <h2 className="text-sm font-semibold text-text">
          {wantsDemo ? "Try a demo contract" : "No contract handy?"}
        </h2>
        <p className="mt-1 text-sm text-text-muted">
          Run ThatContract on a bundled sample to see the full report instantly.
        </p>
        {demos.length > 0 ? (
          <div className="mt-4 flex flex-wrap gap-2">
            {demos.map((d) => (
              <button
                key={d.key}
                type="button"
                onClick={() => runDemo(d.key, d.name)}
                className="group inline-flex items-center gap-2 rounded-lg border border-border bg-panel px-3.5 py-2 text-sm text-text transition-colors hover:bg-panel-hover"
              >
                <span className="h-1.5 w-1.5 rounded-full bg-accent" />
                {d.name}
                <span className="text-xs text-text-faint group-hover:text-text-muted">
                  {d.contractType}
                </span>
              </button>
            ))}
          </div>
        ) : (
          <p className="mt-4 text-xs text-text-faint">
            Demos appear here once the backend is running.
          </p>
        )}
      </section>

      <div className="mt-8">
        <Disclaimer />
      </div>
    </main>
  );
}

function PageHeading() {
  return (
    <header>
      <h1 className="text-3xl font-bold tracking-tight text-text sm:text-4xl">
        Analyze a contract
      </h1>
      <p className="mt-2 text-text-muted">
        Drop a file and ThatContract reads it locally — every clause, risk,
        payment and deadline in plain English.
      </p>
    </header>
  );
}

function toUiError(err: unknown): UiError {
  if (err instanceof ApiClientError) {
    return { message: err.message, hint: err.hint };
  }
  return {
    message: "Something went wrong while analyzing.",
    hint: "Please try again.",
  };
}

export default function AnalyzePage() {
  return (
    <Suspense
      fallback={
        <main className="mx-auto w-full max-w-[760px] px-5 py-20">
          <div className="skeleton h-40 w-full" />
        </main>
      }
    >
      <AnalyzeInner />
    </Suspense>
  );
}
