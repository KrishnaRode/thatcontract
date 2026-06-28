"use client";

import { useRef, useState } from "react";
import { ApiClientError, ask } from "@/lib/api";
import Disclaimer from "@/components/Disclaimer";

interface AskChatProps {
  contractId: string;
  model?: string;
}

interface Turn {
  question: string;
  answer?: string;
  citedClauseIds?: string[];
  grounded?: boolean;
  error?: string;
}

const EXAMPLES = [
  "Can I cancel early, and what does it cost?",
  "What happens if I miss a payment?",
  "Who owns the work I create?",
  "Is there anything unusual I should know?",
];

/** Ask ThatContract — grounded chat over the contract's clauses. */
export default function AskChat({ contractId, model }: AskChatProps) {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  async function send(question: string) {
    const q = question.trim();
    if (!q || busy) return;
    setInput("");
    setBusy(true);
    const idx = turns.length;
    setTurns((t) => [...t, { question: q }]);

    try {
      const res = await ask({ contractId, question: q, model });
      setTurns((t) =>
        t.map((turn, i) =>
          i === idx
            ? {
                ...turn,
                answer: res.answer,
                citedClauseIds: res.citedClauseIds,
                grounded: res.groundagey,
              }
            : turn
        )
      );
    } catch (err) {
      const message =
        err instanceof ApiClientError
          ? err.message
          : "Couldn't get an answer. Try again.";
      setTurns((t) =>
        t.map((turn, i) => (i === idx ? { ...turn, error: message } : turn))
      );
    } finally {
      setBusy(false);
      requestAnimationFrame(() =>
        scrollRef.current?.scrollTo({
          top: scrollRef.current.scrollHeight,
          behavior: "smooth",
        })
      );
    }
  }

  return (
    <div className="rounded-2xl border border-border bg-panel/50 p-5">
      {turns.length > 0 && (
        <div
          ref={scrollRef}
          className="mb-4 max-h-[460px] space-y-4 overflow-y-auto pr-1"
        >
          {turns.map((turn, i) => (
            <div key={i} className="space-y-2">
              <div className="ml-auto w-fit max-w-[85%] rounded-2xl rounded-br-sm bg-accent/15 px-4 py-2.5 text-sm text-text">
                {turn.question}
              </div>
              {turn.answer && (
                <div className="w-fit max-w-[90%] rounded-2xl rounded-bl-sm border border-border bg-bg-soft px-4 py-3 text-sm leading-relaxed text-text">
                  {turn.answer}
                  {turn.citedClauseIds && turn.citedClauseIds.length > 0 && (
                    <p className="mt-2 font-mono text-[11px] text-text-faint">
                      Based on: {turn.citedClauseIds.join(", ")}
                    </p>
                  )}
                  {turn.grounded === false && (
                    <p className="mt-2 text-[11px] text-review">
                      This answer wasn&apos;t directly grounded in a specific
                      clause — double-check against the contract.
                    </p>
                  )}
                </div>
              )}
              {turn.error && (
                <div className="w-fit max-w-[90%] rounded-2xl rounded-bl-sm border border-attention/30 bg-attention/5 px-4 py-3 text-sm text-attention">
                  {turn.error}
                </div>
              )}
              {!turn.answer && !turn.error && i === turns.length - 1 && busy && (
                <div className="flex w-fit items-center gap-2 rounded-2xl rounded-bl-sm border border-border bg-bg-soft px-4 py-3 text-sm text-text-muted">
                  <span className="h-2 w-2 animate-soft-pulse rounded-full bg-accent" />
                  Reading the contract…
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {turns.length === 0 && (
        <div className="mb-4 flex flex-wrap gap-2">
          {EXAMPLES.map((ex) => (
            <button
              key={ex}
              type="button"
              onClick={() => send(ex)}
              disabled={busy}
              className="rounded-full border border-border bg-panel px-3 py-1.5 text-xs text-text-muted transition-colors hover:bg-panel-hover hover:text-text disabled:opacity-50"
            >
              {ex}
            </button>
          ))}
        </div>
      )}

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send(input);
        }}
        className="flex items-center gap-2"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={busy}
          placeholder="Ask anything about this contract…"
          className="flex-1 rounded-xl border border-border bg-bg-soft px-4 py-2.5 text-sm text-text placeholder:text-text-faint focus:border-accent focus:outline-none disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={busy || !input.trim()}
          className="inline-flex items-center justify-center rounded-xl bg-accent px-4 py-2.5 text-sm font-semibold text-white transition-transform hover:brightness-110 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-50"
        >
          Ask
        </button>
      </form>

      <div className="mt-3">
        <Disclaimer text="Answers are grounded in your contract's clauses — but this is understanding, not legal advice." />
      </div>
    </div>
  );
}
