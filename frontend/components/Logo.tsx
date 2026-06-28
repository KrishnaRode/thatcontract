/** ThatContract logo mark — a document with a shield/check motif. */
export default function Logo({ className = "h-9 w-9" }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-label="ThatContract logo"
      role="img"
    >
      {/* Document */}
      <path d="M6 2.5h7l5 5V20a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 6 20Z" />
      <path d="M13 2.5V7a1 1 0 0 0 1 1h4" />
      {/* Lines of text */}
      <path d="M9 12h3" opacity="0.7" />
      <path d="M9 15h2" opacity="0.7" />
      {/* Shield + check, marking "understood & safe" */}
      <path d="M15.5 11.5l2.6.9v2.1c0 1.6-1.1 2.6-2.6 3.2-1.5-.6-2.6-1.6-2.6-3.2v-2.1Z" />
      <path d="M14.4 14.3l.8.8 1.5-1.6" />
    </svg>
  );
}
