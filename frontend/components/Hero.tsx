import Link from "next/link";
import { appConfig } from "@/app.config";
import Logo from "@/components/Logo";

export default function Hero() {
  return (
    <header className="text-center">
      {/* Series chip */}
      <div className="mb-9 flex justify-center">
        <span className="inline-flex items-center gap-2 rounded-full border border-border bg-panel/60 px-3.5 py-1.5 text-xs font-medium text-text-muted backdrop-blur">
          <span className="h-1.5 w-1.5 rounded-full bg-accent" />
          {appConfig.series}
        </span>
      </div>

      {/* Logo + wordmark */}
      <div className="flex items-center justify-center gap-3 sm:gap-4">
        <span className="relative shrink-0 text-accent">
          <span className="absolute inset-0 -z-10 rounded-full bg-accent-soft/25 blur-2xl" />
          <Logo className="h-12 w-12 drop-shadow-[0_0_20px_var(--color-accent-soft)] sm:h-14 sm:w-14" />
        </span>
        <h1 className="text-balance text-5xl font-bold tracking-tight sm:text-6xl">
          <span className="text-text">That</span>
          <span className="text-accent">Contract</span>
        </h1>
      </div>

      <p className="mx-auto mt-5 text-balance text-lg font-medium text-text-muted sm:text-xl">
        {appConfig.tagline}
      </p>

      <p className="mx-auto mt-4 max-w-2xl text-balance text-base leading-relaxed text-text sm:text-lg">
        {appConfig.heroStatement}
      </p>

      <div className="mt-9 flex flex-wrap items-center justify-center gap-3">
        <Link
          href="/analyze"
          className="inline-flex items-center gap-2 rounded-xl bg-accent px-6 py-3 text-[15px] font-semibold text-white shadow-[0_0_36px_-8px_var(--color-accent-soft)] transition-transform hover:brightness-110 active:scale-[0.98]"
        >
          <UploadIcon />
          Upload ThatContract
        </Link>
        <Link
          href="/analyze?demo=1"
          className="inline-flex items-center gap-2 rounded-xl border border-border bg-panel px-6 py-3 text-[15px] font-semibold text-text transition-colors hover:bg-panel-hover active:scale-[0.98]"
        >
          View Demo
        </Link>
      </div>

      <p className="mx-auto mt-5 inline-flex items-center gap-2 text-xs text-text-faint">
        <LockIcon />
        Runs entirely on your machine — your contracts never leave your computer.
      </p>
    </header>
  );
}

function UploadIcon() {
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
      <path d="M12 16V4M7 9l5-5 5 5" />
      <path d="M5 20h14" />
    </svg>
  );
}

function LockIcon() {
  return (
    <svg
      className="h-3.5 w-3.5"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <rect x="3" y="11" width="18" height="11" rx="2" />
      <path d="M7 11V7a5 5 0 0 1 10 0v4" />
    </svg>
  );
}
