/** Shared UI mappings — kept in one place so colors/labels stay consistent. */
import type { Health, RiskLevel } from "./types";

/** Tailwind utility classes for the semantic highlight colors. */
export interface ToneStyle {
  /** e.g. "text-standard" */
  text: string;
  /** subtle tinted background */
  bg: string;
  /** tinted border */
  border: string;
  /** solid dot */
  dot: string;
  /** left accent bar */
  bar: string;
}

export function riskTone(level: RiskLevel): ToneStyle {
  switch (level) {
    case "standard":
      return {
        text: "text-standard",
        bg: "bg-standard/10",
        border: "border-standard/30",
        dot: "bg-standard",
        bar: "bg-standard",
      };
    case "review":
      return {
        text: "text-review",
        bg: "bg-review/10",
        border: "border-review/30",
        dot: "bg-review",
        bar: "bg-review",
      };
    case "attention":
      return {
        text: "text-attention",
        bg: "bg-attention/10",
        border: "border-attention/30",
        dot: "bg-attention",
        bar: "bg-attention",
      };
  }
}

export function riskLabel(level: RiskLevel): string {
  switch (level) {
    case "standard":
      return "Looks standard";
    case "review":
      return "Worth reviewing";
    case "attention":
      return "Needs attention";
  }
}

export interface HealthStyle {
  emoji: string;
  label: string;
  text: string;
  bg: string;
  border: string;
  dot: string;
}

export function healthStyle(health: Health): HealthStyle {
  switch (health) {
    case "standard":
      return {
        emoji: "🟢",
        label: "Looks Standard",
        text: "text-standard",
        bg: "bg-standard/10",
        border: "border-standard/30",
        dot: "bg-standard",
      };
    case "attention":
      return {
        emoji: "🟡",
        label: "Needs Attention",
        text: "text-review",
        bg: "bg-review/10",
        border: "border-review/30",
        dot: "bg-review",
      };
    case "high_risk":
      return {
        emoji: "🔴",
        label: "High Risk",
        text: "text-attention",
        bg: "bg-attention/10",
        border: "border-attention/30",
        dot: "bg-attention",
      };
  }
}

/** Human-friendly relative-ish date for history rows. */
export function formatDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}
