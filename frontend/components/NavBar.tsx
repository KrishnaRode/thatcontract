"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { appConfig } from "@/app.config";
import Logo from "@/components/Logo";
import ThemeToggle from "@/components/ThemeToggle";

const LINKS: { href: string; label: string }[] = [
  { href: "/analyze", label: "Analyze" },
  { href: "/compare", label: "Compare" },
  { href: "/history", label: "History" },
];

export default function NavBar() {
  const pathname = usePathname();

  return (
    <header className="sticky top-0 z-30 border-b border-border-soft bg-bg/80 backdrop-blur-md">
      <nav className="mx-auto flex h-16 w-full max-w-[1100px] items-center gap-4 px-5">
        <Link
          href="/"
          className="flex items-center gap-2.5 text-text transition-opacity hover:opacity-80"
        >
          <span className="relative shrink-0 text-accent">
            <span className="absolute inset-0 -z-10 rounded-full bg-accent-soft/25 blur-xl" />
            <Logo className="h-7 w-7" />
          </span>
          <span className="text-[17px] font-semibold tracking-tight">
            <span className="text-text">That</span>
            <span className="text-accent">Contract</span>
          </span>
        </Link>

        <div className="ml-auto flex items-center gap-1 sm:gap-2">
          {LINKS.map((link) => {
            const active =
              pathname === link.href || pathname.startsWith(link.href + "/");
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
                  active
                    ? "bg-panel text-text"
                    : "text-text-muted hover:bg-panel hover:text-text"
                }`}
              >
                {link.label}
              </Link>
            );
          })}
          <Link
            href="/analyze"
            className="ml-1 hidden rounded-lg bg-accent px-3.5 py-1.5 text-sm font-semibold text-white shadow-[0_0_24px_-6px_var(--color-accent-soft)] transition-transform hover:brightness-110 active:scale-[0.98] sm:inline-flex"
          >
            Upload
          </Link>
          <span className="ml-1">
            <ThemeToggle />
          </span>
        </div>
      </nav>
      <span className="sr-only">{appConfig.series}</span>
    </header>
  );
}
