/** The "what it does" grid on the home page. */

interface Feature {
  title: string;
  body: string;
  icon: React.ReactNode;
}

const FEATURES: Feature[] = [
  {
    title: "Explain every clause",
    body: "Plain-English meaning for each clause — why it exists and what it means for you.",
    icon: <BookIcon />,
  },
  {
    title: "Detect hidden risks",
    body: "Gentle, clear flags on the terms most people skim past.",
    icon: <ShieldIcon />,
  },
  {
    title: "Find negotiation opportunities",
    body: "Where you can reasonably ask for better wording — with suggestions.",
    icon: <HandshakeIcon />,
  },
  {
    title: "Extract money commitments",
    body: "Every fee, payment and penalty pulled into one clear table.",
    icon: <CoinIcon />,
  },
  {
    title: "Highlight deadlines",
    body: "Dates and timeframes laid out on a clean visual timeline.",
    icon: <ClockIcon />,
  },
  {
    title: "Compare contracts",
    body: "Put two agreements side by side and see which favors you.",
    icon: <CompareIcon />,
  },
  {
    title: "Ask questions",
    body: "Chat with your contract — answers grounded in the actual clauses.",
    icon: <ChatIcon />,
  },
  {
    title: "Everything runs locally",
    body: "100% on your laptop via Ollama. Nothing is uploaded, ever.",
    icon: <LockIcon />,
  },
];

export default function FeatureGrid() {
  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
      {FEATURES.map((f) => (
        <div
          key={f.title}
          className="group rounded-2xl border border-border bg-panel/60 p-5 transition-colors hover:bg-panel"
        >
          <span className="inline-flex h-10 w-10 items-center justify-center rounded-xl border border-border bg-bg-soft text-accent transition-transform group-hover:scale-105">
            {f.icon}
          </span>
          <h3 className="mt-4 text-[15px] font-semibold text-text">
            {f.title}
          </h3>
          <p className="mt-1.5 text-sm leading-relaxed text-text-muted">
            {f.body}
          </p>
        </div>
      ))}
    </div>
  );
}

const ico = "h-5 w-5";
const props = {
  className: ico,
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.8,
  strokeLinecap: "round" as const,
  strokeLinejoin: "round" as const,
  "aria-hidden": true,
};

function BookIcon() {
  return (
    <svg {...props}>
      <path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2Z" />
      <path d="M4 19a2 2 0 0 0 2 2h13" />
    </svg>
  );
}
function ShieldIcon() {
  return (
    <svg {...props}>
      <path d="M12 3l7 2.5v5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9v-5Z" />
      <path d="M9 12l2 2 4-4" />
    </svg>
  );
}
function HandshakeIcon() {
  return (
    <svg {...props}>
      <path d="m11 17 2 2a1 1 0 0 0 3-3" />
      <path d="m14 14 2.5 2.5a1 1 0 0 0 3-3l-3.9-3.9a2 2 0 0 0-2.8 0l-.8.8a1 1 0 0 1-1.4 0l-1.6-1.6a2 2 0 0 0-2.8 0L4 11" />
      <path d="m21 3-3 3M3 21l3-3" />
    </svg>
  );
}
function CoinIcon() {
  return (
    <svg {...props}>
      <circle cx="12" cy="12" r="8" />
      <path d="M12 7v10M9.5 9.5a2.5 2 0 0 1 5 0c0 2-5 1-5 3a2.5 2 0 0 0 5 0" />
    </svg>
  );
}
function ClockIcon() {
  return (
    <svg {...props}>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 2" />
    </svg>
  );
}
function CompareIcon() {
  return (
    <svg {...props}>
      <path d="M12 3v18" />
      <path d="M5 7H3l3-4 3 4H7v6h2l-3 4-3-4h2Z" />
      <path d="M17 17h-2l3 4 3-4h-2v-6h2l-3-4-3 4h2Z" />
    </svg>
  );
}
function ChatIcon() {
  return (
    <svg {...props}>
      <path d="M21 12a8 8 0 0 1-8 8H5l-2 2V12a8 8 0 0 1 8-8h2a8 8 0 0 1 8 8Z" />
      <path d="M9 11h6M9 14h4" />
    </svg>
  );
}
function LockIcon() {
  return (
    <svg {...props}>
      <rect x="3.5" y="11" width="17" height="10" rx="2" />
      <path d="M7.5 11V7a4.5 4.5 0 0 1 9 0v4" />
    </svg>
  );
}
