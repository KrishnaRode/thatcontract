"use client";

import { useEffect, useMemo, useState } from "react";
import { CONTRACT_TIPS } from "@/lib/contractTips";

const STAGES = [
  "Reading every page…",
  "Finding important clauses…",
  "Looking for hidden risks…",
  "Understanding legal language…",
  "Building your report…",
  "Almost done…",
];

/** Shuffles a copy (Fisher–Yates) so the tips don't always start the same. */
function shuffle<T>(arr: T[]): T[] {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/**
 * Shown while a contract is analyzing. Local models can take a minute or two,
 * so we keep it engaging: the stage line advances, and a steady stream of
 * contract tips & fun facts rotates for the entire wait — purely client-side,
 * so it never competes with the model for the answer.
 */
export default function ProgressLines({ fileName }: { fileName?: string }) {
  const [stage, setStage] = useState(0);
  const tips = useMemo(() => shuffle(CONTRACT_TIPS), []);
  const [tip, setTip] = useState(0);

  // Stage indicator advances toward the last line and holds there.
  useEffect(() => {
    const id = setInterval(
      () => setStage((i) => Math.min(i + 1, STAGES.length - 1)),
      4000
    );
    return () => clearInterval(id);
  }, []);

  // Tips rotate continuously (looping) until the report arrives.
  useEffect(() => {
    const id = setInterval(() => setTip((i) => (i + 1) % tips.length), 5200);
    return () => clearInterval(id);
  }, [tips.length]);

  return (
    <div className="animate-rise rounded-2xl border border-border bg-panel p-7">
      {/* stage */}
      <div className="flex items-center gap-3">
        <span className="h-2.5 w-2.5 animate-soft-pulse rounded-full bg-accent" />
        <p
          key={stage}
          className="animate-rise text-[15px] font-medium text-text"
          aria-live="polite"
        >
          {STAGES[stage]}
        </p>
      </div>
      {fileName && (
        <p className="mt-1.5 pl-[1.4rem] text-xs text-text-faint">{fileName}</p>
      )}
      <div className="mt-3 flex gap-1.5 pl-[1.4rem]">
        {STAGES.map((_, i) => (
          <span
            key={i}
            className={`h-1 flex-1 rounded-full transition-colors ${
              i <= stage ? "bg-accent" : "bg-border"
            }`}
          />
        ))}
      </div>

      {/* rotating contract tip / fun fact */}
      <div className="mt-6 rounded-xl border border-border-soft bg-bg-soft p-5">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.14em] text-accent">
          <BulbIcon />
          While ThatContract reads
        </div>
        <p
          key={tip}
          className="animate-rise mt-2.5 text-[15px] leading-relaxed text-text"
        >
          {tips[tip]}
        </p>
      </div>

      <p className="mt-6 text-xs text-text-faint">
        Local models think at their own pace — a full contract can take a minute
        or two on a laptop. Nothing is being uploaded.
      </p>
    </div>
  );
}

function BulbIcon() {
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
      <path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.1h6c0-.8.4-1.6 1-2.1A7 7 0 0 0 12 2Z" />
    </svg>
  );
}
