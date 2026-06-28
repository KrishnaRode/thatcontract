/** The always-present, gentle not-legal-advice note. */
export default function Disclaimer({
  text,
  className = "",
}: {
  text?: string;
  className?: string;
}) {
  return (
    <p
      className={`inline-flex items-start gap-2 text-xs leading-relaxed text-text-faint ${className}`}
    >
      <svg
        className="mt-0.5 h-3.5 w-3.5 shrink-0"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
      >
        <circle cx="12" cy="12" r="10" />
        <path d="M12 16v-4M12 8h.01" />
      </svg>
      <span>
        {text ??
          "ThatContract helps you understand — it is not legal advice. For decisions that matter, talk to a qualified lawyer."}
      </span>
    </p>
  );
}
