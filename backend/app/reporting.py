"""Render a ContractReport to HTML, Markdown, or JSON.

The HTML is a clean, standalone document styled to match the ThatContract /
"Free AI. Real Problems. Every Sunday." premium dark theme (see design.md).
"""
from __future__ import annotations

import html
import json

_HEALTH_LABEL = {
    "standard": ("Looks Standard", "#34d399"),
    "attention": ("Needs Attention", "#fbbf24"),
    "high_risk": ("High Risk", "#f87171"),
}
_RISK_COLOR = {"standard": "#34d399", "review": "#fbbf24", "attention": "#f87171"}


def to_json(report: dict) -> str:
    clean = {k: v for k, v in report.items() if not k.startswith("_")}
    return json.dumps(clean, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------
def to_markdown(report: dict) -> str:
    h_label = _HEALTH_LABEL.get(report["health"], (report["health"], ""))[0]
    lines: list[str] = []
    lines.append(f"# {report['fileName']}")
    lines.append("")
    lines.append(f"**Contract type:** {report['contractType']}  ")
    lines.append(f"**Overall:** {h_label}  ")
    lines.append(f"**Pages:** {report['pageCount']} · **Reading time:** {report['readingTimeMin']} min  ")
    lines.append(f"**Analyzed with:** {report['model']}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(report["summary"])
    lines.append("")

    c = report["counts"]
    lines.append("## At a glance")
    lines.append("")
    lines.append(
        f"- Clauses: {c['clauses']}\n- Things to notice: {c['risks']}\n"
        f"- Things worth discussing: {c['opportunities']}\n"
        f"- Money items: {c['money']}\n- Deadlines: {c['deadlines']}"
    )
    lines.append("")

    if report["thingsToNotice"]:
        lines.append("## Things You Should Notice")
        lines.append("")
        for x in report["thingsToNotice"]:
            lines.append(f"- {x}")
        lines.append("")

    if report["thingsWorthDiscussing"]:
        lines.append("## Things Worth Discussing")
        lines.append("")
        for x in report["thingsWorthDiscussing"]:
            lines.append(f"- {x}")
        lines.append("")

    if report["money"]:
        lines.append("## Money")
        lines.append("")
        for m in report["money"]:
            freq = f" {m['frequency']}" if m.get("frequency") else ""
            lines.append(f"- **{m['type']}:** {m['currency']} {m['amount']}{freq} — {m.get('plainEnglish','')}")
        lines.append("")

    if report["deadlines"]:
        lines.append("## Dates & Deadlines")
        lines.append("")
        for d in report["deadlines"]:
            lines.append(f"- **{d['type']}:** {d['when']} — {d.get('plainEnglish','')}")
        lines.append("")

    lines.append("## Clauses")
    lines.append("")
    for cl in report["clauses"]:
        lines.append(f"### {cl['title']}  _( {cl['category']} · {cl['riskLevel']} )_")
        lines.append("")
        if cl.get("plainExplanation"):
            lines.append(cl["plainExplanation"])
            lines.append("")
        if cl.get("whyExists"):
            lines.append(f"**Why it exists:** {cl['whyExists']}")
        if cl.get("potentialRisk"):
            lines.append(f"**Worth noticing:** {cl['potentialRisk']}")
        if cl.get("negotiationSuggestion"):
            lines.append(f"**Worth discussing:** {cl['negotiationSuggestion']}")
        lines.append("")

    if report["missingClauses"]:
        lines.append("## Clauses You Might Expect (but didn't find)")
        lines.append("")
        for mc in report["missingClauses"]:
            lines.append(f"- **{mc['label']}** — {mc['whyExpected']}")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append(f"_{report['disclaimer']}_")
    return "\n".join(lines)


# --------------------------------------------------------------------------
def _chip(text: str, color: str) -> str:
    return (
        f'<span style="display:inline-block;padding:2px 10px;border-radius:999px;'
        f'font-size:12px;font-weight:600;color:{color};border:1px solid {color}55;'
        f'background:{color}15;">{html.escape(text)}</span>'
    )


def to_html(report: dict) -> str:
    e = html.escape
    h_label, h_color = _HEALTH_LABEL.get(report["health"], (report["health"], "#9aa3b5"))
    c = report["counts"]

    def clause_block(cl: dict) -> str:
        rc = _RISK_COLOR.get(cl["riskLevel"], "#9aa3b5")
        parts = [f'<h3 style="margin:0 0 6px">{e(cl["title"])}</h3>']
        parts.append(
            '<div style="margin-bottom:10px">'
            + _chip(cl["category"], "#6d8bff")
            + " "
            + _chip(cl["riskLevel"], rc)
            + " "
            + _chip(cl["source"], "#9aa3b5")
            + "</div>"
        )
        if cl.get("plainExplanation"):
            parts.append(f'<p style="color:#e8ebf2">{e(cl["plainExplanation"])}</p>')
        for label, key in (
            ("Why it exists", "whyExists"),
            ("What it means for you", "whatItMeans"),
            ("Example", "exampleScenario"),
            ("Worth noticing", "potentialRisk"),
            ("Worth discussing", "negotiationSuggestion"),
            ("If overlooked", "ifIgnored"),
        ):
            if cl.get(key):
                parts.append(
                    f'<p style="margin:4px 0;color:#9aa3b5"><strong style="color:#c7cedb">{label}:</strong> {e(cl[key])}</p>'
                )
        parts.append(
            f'<details style="margin-top:8px"><summary style="cursor:pointer;color:#5d6678">Original text</summary>'
            f'<pre style="white-space:pre-wrap;background:#0a0c14;border:1px solid #1c2333;'
            f'border-radius:8px;padding:12px;color:#9aa3b5;font-size:13px;overflow:auto">{e(cl["originalText"])}</pre></details>'
        )
        return (
            '<div style="background:#0e1119;border:1px solid #1c2333;border-radius:14px;'
            f'padding:18px;margin-bottom:14px">{"".join(parts)}</div>'
        )

    money_rows = "".join(
        f"<tr><td>{e(m['type'])}</td><td>{e(m['currency'])} {e(m['amount'])}</td>"
        f"<td>{e(m.get('frequency',''))}</td><td style='color:#9aa3b5'>{e(m.get('plainEnglish',''))}</td></tr>"
        for m in report["money"]
    )
    deadline_rows = "".join(
        f"<tr><td>{e(d['type'])}</td><td>{e(d['when'])}</td>"
        f"<td style='color:#9aa3b5'>{e(d.get('plainEnglish',''))}</td></tr>"
        for d in report["deadlines"]
    )

    notice_items = "".join(f"<li>{e(x)}</li>" for x in report["thingsToNotice"])
    discuss_items = "".join(f"<li>{e(x)}</li>" for x in report["thingsWorthDiscussing"])
    missing_items = "".join(
        f"<li><strong>{e(m['label'])}</strong> — <span style='color:#9aa3b5'>{e(m['whyExpected'])}</span></li>"
        for m in report["missingClauses"]
    )
    clause_html = "".join(clause_block(cl) for cl in report["clauses"])

    def section(title: str, body: str) -> str:
        if not body:
            return ""
        return (
            f'<h2 style="font-size:13px;letter-spacing:.08em;text-transform:uppercase;'
            f'color:#5d6678;margin:30px 0 12px">{e(title)}</h2>{body}'
        )

    table_style = (
        "width:100%;border-collapse:collapse;font-size:14px;"
        "background:#0e1119;border:1px solid #1c2333;border-radius:12px;overflow:hidden"
    )
    th = 'style="text-align:left;padding:10px 12px;color:#5d6678;border-bottom:1px solid #1c2333"'
    td_wrap = lambda rows, headers: (
        f'<table style="{table_style}"><thead><tr>'
        + "".join(f"<th {th}>{h}</th>" for h in headers)
        + "</tr></thead><tbody style='[color:#e8ebf2]'>"
        + rows.replace("<td>", '<td style="padding:10px 12px;border-bottom:1px solid #161b28;color:#e8ebf2">')
        + "</tbody></table>"
    )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(report['fileName'])} — ThatContract</title>
<style>
  body {{ margin:0; background:#05060a; color:#e8ebf2;
    font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
    line-height:1.6; }}
  .wrap {{ max-width:900px; margin:0 auto; padding:48px 24px 80px; }}
  a {{ color:#6d8bff; }}
  h1 {{ font-size:28px; letter-spacing:-0.02em; margin:0 0 4px; }}
  pre {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; }}
  table td {{ vertical-align:top; }}
  ul {{ padding-left:18px; }}
  li {{ margin:6px 0; }}
</style></head>
<body><div class="wrap">
  <div style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#6d8bff;margin-bottom:10px">
    ThatContract · Local Analysis
  </div>
  <h1>{e(report['fileName'])}</h1>
  <div style="color:#9aa3b5;margin-bottom:14px">{e(report['contractType'])}</div>
  <div style="margin-bottom:18px">{_chip(h_label, h_color)}
    &nbsp; <span style="color:#5d6678">{report['pageCount']} pages · {report['readingTimeMin']} min read · model: {e(report['model'])}</span>
  </div>

  <div style="background:#0a0c14;border:1px solid #1c2333;border-radius:14px;padding:18px 20px;margin-bottom:8px">
    <div style="font-size:13px;color:#5d6678;text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px">Summary</div>
    <div>{e(report['summary'])}</div>
  </div>

  <div style="display:flex;gap:10px;flex-wrap:wrap;margin:16px 0 4px">
    {''.join(
        f'<div style="flex:1;min-width:120px;background:#0e1119;border:1px solid #1c2333;border-radius:12px;padding:14px"><div style="font-size:24px;font-weight:700">{v}</div><div style="color:#5d6678;font-size:12px;text-transform:uppercase;letter-spacing:.06em">{k}</div></div>'
        for k, v in (("Clauses", c['clauses']), ("To Notice", c['risks']), ("To Discuss", c['opportunities']), ("Money", c['money']), ("Deadlines", c['deadlines']))
    )}
  </div>

  {section("Things You Should Notice", f"<ul>{notice_items}</ul>" if notice_items else "")}
  {section("Things Worth Discussing", f"<ul>{discuss_items}</ul>" if discuss_items else "")}
  {section("Money", td_wrap(money_rows, ["Type","Amount","Frequency","Plain English"]) if money_rows else "")}
  {section("Dates & Deadlines", td_wrap(deadline_rows, ["Type","When","Plain English"]) if deadline_rows else "")}
  {section("Clauses You Might Expect", f"<ul>{missing_items}</ul>" if missing_items else "")}
  {section("Clauses", clause_html)}

  <div style="margin-top:40px;padding-top:20px;border-top:1px solid #1c2333;color:#5d6678;font-size:13px">
    {e(report['disclaimer'])}
  </div>
</div></body></html>"""
