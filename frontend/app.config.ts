/**
 * ─────────────────────────────────────────────────────────────
 *  PRODUCT IDENTITY  —  ThatContract
 * ─────────────────────────────────────────────────────────────
 *  Single source of truth for branding & series identity.
 *  Part of the "Free AI. Real Problems. Every Sunday." series.
 */
export const appConfig = {
  /** Product name shown in the hero + browser tab. */
  name: "ThatContract",

  /** One-line value proposition under the title. */
  tagline: "Understand before you sign.",

  /** The big hero statement on the home page. */
  heroStatement:
    "Drop any contract. Understand it in minutes. Everything stays on your laptop.",

  /** Longer description for <meta> tags + README. */
  description:
    "ThatContract reads any contract and explains it in warm, plain English — every clause, the hidden risks, the money you owe, the deadlines you must hit, and where you can negotiate. It runs entirely locally with Ollama, so nothing ever leaves your computer. Educational only — not legal advice.",

  /** Series branding — keep as-is. */
  series: "Free AI. Real Problems. Every Sunday.",

  /** Public repo URL. */
  repoUrl: "https://github.com/KrishnaRode/thatcontract",
} as const;

export type AppConfig = typeof appConfig;
