"""Report generation utilities for procurement audit outputs."""

from __future__ import annotations

from html import escape
from pathlib import Path

from procurement_auditor.audit import AuditFinding, findings_to_rows, total_overcharge
from procurement_auditor.llm import draft_dispute_email


def write_outputs(output_dir: Path, findings: list[AuditFinding]) -> None:
    """Write report hub, executive summary, and dispute email drafts."""

    output_dir.mkdir(parents=True, exist_ok=True)
    email_dir = output_dir / "dispute_emails"
    email_dir.mkdir(parents=True, exist_ok=True)

    drafts = []
    for finding in findings:
        email = draft_dispute_email(finding)
        email_path = email_dir / f"{finding.invoice_id}_{finding.issue_type.replace(' ', '_')}.md"
        email_path.write_text(email, encoding="utf-8")
        drafts.append((finding, email_path, email))

    (output_dir / "Dispute_Email_Drafts.md").write_text(
        "\n\n---\n\n".join(email for _, _, email in drafts),
        encoding="utf-8",
    )
    (output_dir / "Executive_Summary.md").write_text(_summary_markdown(findings), encoding="utf-8")
    (output_dir / "Procurement_Audit_Report.html").write_text(_report_html(findings, drafts), encoding="utf-8")


def _summary_markdown(findings: list[AuditFinding]) -> str:
    """Build a markdown executive summary for procurement leadership."""

    critical = sum(1 for finding in findings if finding.severity == "Critical")
    high = sum(1 for finding in findings if finding.severity == "High")
    medium = sum(1 for finding in findings if finding.severity == "Medium")
    return f"""# Procurement Audit Executive Summary

## Summary

- Total Findings: {len(findings)}
- Critical Findings: {critical}
- High Findings: {high}
- Medium Findings: {medium}
- Estimated Recoverable Overcharge: ${total_overcharge(findings):,.2f}

## Recommended Management Action

Prioritize critical duplicate billings and contract rate overcharges for immediate supplier dispute. Hold payment on missing-contract and currency-mismatch items until procurement validates terms.
"""


def _report_html(findings: list[AuditFinding], drafts: list[tuple[AuditFinding, Path, str]]) -> str:
    """Build a browser-based procurement audit report hub."""

    findings_rows = "".join(
        "<tr>"
        f"<td>{escape(finding.severity)}</td>"
        f"<td>{escape(finding.issue_type)}</td>"
        f"<td>{escape(finding.supplier_name)}</td>"
        f"<td>{escape(finding.invoice_id)}</td>"
        f"<td>${finding.estimated_overcharge:,.2f}</td>"
        f"<td>{escape(finding.recommended_action)}</td>"
        "</tr>"
        for finding in findings
    )
    email_links = "".join(
        f"<li><a href='dispute_emails/{escape(path.name)}'>{escape(finding.invoice_id)} - {escape(finding.issue_type)}</a></li>"
        for finding, path, _ in drafts
    )
    rows = findings_to_rows(findings)
    issue_count = len(rows)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Procurement Audit Report</title>
  <style>
    body {{ margin: 0; font-family: Arial, sans-serif; color: #1f2933; background: #f5f7fa; }}
    header {{ background: #0f3d3e; color: white; padding: 30px 38px; }}
    main {{ max-width: 1120px; margin: 0 auto; padding: 28px 36px; }}
    h1 {{ margin: 0 0 6px; }}
    h2 {{ margin: 28px 0 12px; }}
    .subtle {{ color: #d8eeee; margin: 0; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; }}
    .card {{ background: white; border: 1px solid #d9e2ec; border-radius: 8px; padding: 16px; }}
    .metric {{ font-size: 28px; font-weight: 700; }}
    table {{ width: 100%; border-collapse: collapse; background: white; border: 1px solid #d9e2ec; }}
    th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #edf2f7; vertical-align: top; }}
    th {{ background: #eef4f8; font-size: 13px; text-transform: uppercase; letter-spacing: .04em; }}
    a {{ color: #05603a; font-weight: 700; text-decoration: none; }}
  </style>
</head>
<body>
  <header>
    <h1>Procurement Audit Report</h1>
    <p class="subtle">Contract compliance, invoice leakage detection, and dispute automation output.</p>
  </header>
  <main>
    <section class="grid">
      <div class="card"><div class="metric">{issue_count}</div><div>Total Findings</div></div>
      <div class="card"><div class="metric">${total_overcharge(findings):,.0f}</div><div>Estimated Recoverable Overcharge</div></div>
      <div class="card"><div class="metric">{sum(1 for finding in findings if finding.severity == "Critical")}</div><div>Critical Findings</div></div>
    </section>

    <h2>Table of Contents</h2>
    <div class="card">
      <p><a href="Findings.csv">Findings.csv</a></p>
      <p><a href="Executive_Summary.md">Executive_Summary.md</a></p>
      <p><a href="Dispute_Email_Drafts.md">Dispute_Email_Drafts.md</a></p>
    </div>

    <h2>Findings Summary</h2>
    <table>
      <thead><tr><th>Severity</th><th>Issue</th><th>Supplier</th><th>Invoice</th><th>Estimated Overcharge</th><th>Recommended Action</th></tr></thead>
      <tbody>{findings_rows}</tbody>
    </table>

    <h2>Dispute Email Drafts</h2>
    <div class="card"><ul>{email_links}</ul></div>
  </main>
</body>
</html>
"""
