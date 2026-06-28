"use client";

import { useEffect, useState } from "react";
import { getOllama } from "@/lib/api";
import { ApiClientError } from "@/lib/api";
import type { OllamaStatus } from "@/lib/types";

interface ModelSelectProps {
  value: string;
  onChange: (model: string) => void;
  disabled?: boolean;
  /** Called when Ollama status resolves so the parent can warn if it's down. */
  onStatus?: (status: OllamaStatus | null, error?: ApiClientError) => void;
}

/** Picks an Ollama model from /api/ollama. Degrades gracefully if offline. */
export default function ModelSelect({
  value,
  onChange,
  disabled,
  onStatus,
}: ModelSelectProps) {
  const [models, setModels] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState<boolean | null>(null);

  useEffect(() => {
    let active = true;
    getOllama()
      .then((status) => {
        if (!active) return;
        setModels(status.models);
        setRunning(status.running);
        if (!value && (status.default || status.models[0])) {
          onChange(status.default || status.models[0]);
        }
        onStatus?.(status);
      })
      .catch((err) => {
        if (!active) return;
        setRunning(false);
        onStatus?.(null, err instanceof ApiClientError ? err : undefined);
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="flex flex-col gap-1.5">
      <label className="text-xs font-medium text-text-faint" htmlFor="model">
        Local model
      </label>
      <div className="relative">
        <select
          id="model"
          value={value}
          disabled={disabled || loading || models.length === 0}
          onChange={(e) => onChange(e.target.value)}
          className="w-full appearance-none rounded-lg border border-border bg-panel py-2 pl-3 pr-9 text-sm text-text transition-colors hover:bg-panel-hover focus:border-accent focus:outline-none disabled:opacity-60"
        >
          {loading && <option>Detecting models…</option>}
          {!loading && models.length === 0 && (
            <option>{running === false ? "Ollama offline" : "Auto"}</option>
          )}
          {models.map((m) => (
            <option key={m} value={m}>
              {m}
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
