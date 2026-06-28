import FeatureGrid from "@/components/FeatureGrid";
import Hero from "@/components/Hero";

const DOC_TYPES = [
  "Employment contracts",
  "Rental & lease agreements",
  "Freelance & service agreements",
  "NDAs",
  "Loan agreements",
  "Terms of service",
  "Vendor & SaaS contracts",
  "Partnership agreements",
];

const FILE_TYPES = ["PDF", "DOCX", "TXT", "Images (PNG / JPG)"];

export default function HomePage() {
  return (
    <main className="mx-auto w-full max-w-[1100px] px-5 py-14 sm:py-20">
      <section className="animate-rise">
        <Hero />
      </section>

      <section className="animate-rise mt-20">
        <SectionLabel>What it does</SectionLabel>
        <FeatureGrid />
      </section>

      <section className="animate-rise mt-16 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="rounded-2xl border border-border bg-panel/60 p-6">
          <h3 className="text-sm font-semibold uppercase tracking-[0.14em] text-accent">
            Document types
          </h3>
          <p className="mt-1.5 text-sm text-text-muted">
            ThatContract understands the agreements you actually run into.
          </p>
          <ul className="mt-4 flex flex-wrap gap-2">
            {DOC_TYPES.map((d) => (
              <li
                key={d}
                className="rounded-full border border-border bg-bg-soft px-3 py-1.5 text-[13px] text-text"
              >
                {d}
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-2xl border border-border bg-panel/60 p-6">
          <h3 className="text-sm font-semibold uppercase tracking-[0.14em] text-accent">
            File types
          </h3>
          <p className="mt-1.5 text-sm text-text-muted">
            Drop in whatever you have — we read the text for you.
          </p>
          <ul className="mt-4 flex flex-wrap gap-2">
            {FILE_TYPES.map((f) => (
              <li
                key={f}
                className="rounded-full border border-border bg-bg-soft px-3 py-1.5 text-[13px] font-medium text-text"
              >
                {f}
              </li>
            ))}
          </ul>
          <p className="mt-5 inline-flex items-center gap-2 text-xs text-text-faint">
            <span className="h-1.5 w-1.5 rounded-full bg-standard" />
            Powered by your local Ollama models — private by design.
          </p>
        </div>
      </section>
    </main>
  );
}

function SectionLabel({ children }: { children: React.ReactNode }) {
  return (
    <h2 className="mb-6 text-sm font-semibold uppercase tracking-[0.14em] text-text-faint">
      {children}
    </h2>
  );
}
