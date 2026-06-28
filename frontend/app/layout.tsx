import type { Metadata } from "next";
import { appConfig } from "@/app.config";
import NavBar from "@/components/NavBar";
import { themeInitScript } from "@/lib/theme";
import "./globals.css";

export const metadata: Metadata = {
  title: `${appConfig.name} — ${appConfig.tagline}`,
  description: appConfig.description,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        {/* Set theme before paint to avoid a flash of the wrong palette. */}
        <script dangerouslySetInnerHTML={{ __html: themeInitScript }} />
      </head>
      <body>
        <NavBar />
        {children}
        <footer className="mx-auto mt-20 w-full max-w-[1100px] border-t border-border-soft px-5 py-8 text-center text-xs text-text-faint">
          {appConfig.name} · {appConfig.series} · Local AI via Ollama · Not
          legal advice
        </footer>
      </body>
    </html>
  );
}
