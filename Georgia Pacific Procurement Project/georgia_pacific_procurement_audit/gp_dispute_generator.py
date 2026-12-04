"""Generate Georgia-Pacific supplier dispute documentation from audit findings.

This file is the action layer of the prototype. The audit engine identifies and
quantifies exceptions; this script turns those validated findings into supplier
communication. The optional LLM workflow is deliberately limited to drafting
language, while the financial variance remains controlled by deterministic
Python logic.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def load_violations() -> list[dict[str, object]]:
    """Load flagged contract violations created by the audit script."""

    return json.loads((OUTPUT_DIR / "GP_Flagged_Violations.json").read_text(encoding="utf-8"))


def load_escalation_threshold() -> float:
    """Load the 30-day vendor leakage threshold from the contract rules file."""

    contract = json.loads((DATA_DIR / "gp_master_contract.json").read_text(encoding="utf-8"))
    thresholds = contract.get("financial_thresholds", {})
    return float(thresholds.get("vendor_escalation_threshold", 25000.00))


def supplier_leakage_totals(violations: list[dict[str, object]]) -> dict[str, float]:
    """Aggregate recoverable leakage by supplier for executive escalation logic.

    The result determines whether each supplier receives a standard credit memo
    request or an executive demand for credit memo.
    """

    totals: dict[str, float] = {}
    for violation in violations:
        supplier = str(violation["Supplier Name"])
        totals[supplier] = totals.get(supplier, 0.0) + float(violation["Variance Amount"])
    return totals


def draft_email(violation: dict[str, object], escalation: bool, vendor_total: float, threshold: float) -> str:
    """Draft a dispute email using an LLM when enabled, otherwise fallback text.

    This function checks project-local environment settings. If live LLM
    drafting is not enabled, the project still produces deterministic,
    professional emails so the prototype is reproducible without API keys.
    """

    load_dotenv(PROJECT_ROOT / ".env", override=True)
    if os.getenv("ENABLE_LLM_DRAFTING", "false").lower() == "true" and os.getenv("OPENAI_API_KEY"):
        try:
            return _draft_with_openai(violation, escalation, vendor_total, threshold)
        except requests.RequestException:
            return _fallback_email(violation, escalation, vendor_total, threshold)
    return _fallback_email(violation, escalation, vendor_total, threshold)


def write_disputes(violations: list[dict[str, object]]) -> None:
    """Write one dispute email per violation plus a consolidated markdown file."""

    dispute_dir = OUTPUT_DIR / "dispute_emails"
    dispute_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale drafts so the output folder reflects only the latest audit.
    for stale_draft in dispute_dir.glob("*.md"):
        stale_draft.unlink()
    threshold = load_escalation_threshold()
    leakage_totals = supplier_leakage_totals(violations)
    drafts = []
    for violation in violations:
        # Escalation is based on total supplier leakage across the cycle, not
        # only the individual invoice variance.
        vendor_total = leakage_totals[str(violation["Supplier Name"])]
        escalation = vendor_total >= threshold
        violation["Escalation Level"] = "Executive Demand for Credit Memo" if escalation else "Standard Credit Memo Request"
        violation["30-Day Vendor Leakage"] = round(vendor_total, 2)
        violation["Escalation Threshold"] = threshold
        email = draft_email(violation, escalation, vendor_total, threshold)
        filename = f"{violation['Invoice ID']}_{str(violation['Issue Type']).replace(' ', '_')}.md"
        (dispute_dir / filename).write_text(email, encoding="utf-8")
        drafts.append(email)
    (OUTPUT_DIR / "GP_Dispute_Email_Drafts.md").write_text("\n\n---\n\n".join(drafts), encoding="utf-8")
    (OUTPUT_DIR / "GP_Dispute_Report.html").write_text(_report_html(violations), encoding="utf-8")


def _draft_with_openai(violation: dict[str, object], escalation: bool, vendor_total: float, threshold: float) -> str:
    """Call OpenAI's Responses API to draft a supplier dispute email.

    The prompt receives structured evidence from the audit engine and asks the
    model to express it professionally. It does not ask the model to calculate
    the variance or decide whether the finding is valid.
    """

    tone = "executive-level demand for credit memo" if escalation else "standard professional credit memo request"
    prompt = f"""
You are an automated procurement analyst at Georgia-Pacific.
You detected a pricing violation from {violation['Supplier Name']} on invoice {violation['Invoice ID']}.

Generate a professional, highly precise {tone} citing:
- Contracted rate: {violation['Contract Rate']}
- Billed rate: {violation['Billed Rate']}
- Environmental surcharge cap: {violation['Surcharge Cap']}
- Billed environmental surcharge: {violation['Environmental Surcharge']}
- Expected cost: {violation['Expected Cost']}
- Expected base cost: {violation.get('Expected Base Cost')}
- Allowed surcharge cost: {violation.get('Allowed Surcharge Cost')}
- Actual cost: {violation['Actual Cost']}
- Exact variance amount: {violation['Variance Amount']}
- Contract clause breached: {violation.get('Contract Clause Breached')}
- 30-day supplier leakage total: {vendor_total}
- Executive escalation threshold: {threshold}

Ask for a credit memo for the exact variance amount.
"""
    response = requests.post(
        "https://api.openai.com/v1/responses",
        headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}", "Content-Type": "application/json"},
        json={"model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), "input": prompt, "temperature": 0.2},
        timeout=45,
    )
    response.raise_for_status()
    return response.json().get("output_text", _fallback_email(violation, escalation, vendor_total, threshold)).strip()


def _fallback_email(violation: dict[str, object], escalation: bool, vendor_total: float, threshold: float) -> str:
    """Create a deterministic dispute email without an LLM API key.

    This keeps the project usable in offline or no-key environments while still
    producing a supplier-ready business document.
    """

    contract_rate = _money_or_na(violation["Contract Rate"])
    surcharge_cap = _money_or_na(violation["Surcharge Cap"])
    expected_base_cost = _money_or_na(violation.get("Expected Base Cost"))
    allowed_surcharge_cost = _money_or_na(violation.get("Allowed Surcharge Cost"))
    subject = "Executive Demand for Credit Memo" if escalation else "Credit Memo Request"
    escalation_note = (
        f"The current 30-day leakage total for this supplier is ${vendor_total:,.2f}, which exceeds the ${threshold:,.2f} executive escalation threshold."
        if escalation
        else f"The current 30-day leakage total for this supplier is ${vendor_total:,.2f}, below the ${threshold:,.2f} executive escalation threshold."
    )
    resolution = (
        "Please issue an executive-level credit memo for the exact variance amount"
        if escalation
        else "Please issue a credit memo for the exact variance amount"
    )
    return f"""Subject: {subject} for Invoice {violation['Invoice ID']}

Dear {violation['Supplier Name']} Accounts Receivable Team,

Georgia-Pacific completed a contract compliance review of invoice {violation['Invoice ID']} and identified the following issue:

Escalation Level: {violation.get('Escalation Level')}
30-Day Vendor Leakage: ${vendor_total:,.2f}
Escalation Threshold: ${threshold:,.2f}
Issue Type: {violation['Issue Type']}
Contract Clause Breached: {violation.get('Contract Clause Breached', 'Not Available')}
Origin Location: {violation.get('Origin Location', 'Not Available')}
Plant Location: {violation['Plant Location']}
Destination Site Type: {violation.get('Destination Site Type', 'Not Available')}
Item: {violation['Item Code']} - {violation['Item Description']}
Billed Rate: ${float(violation['Billed Rate']):,.2f}
Contract Rate: {contract_rate}
Environmental Surcharge: ${float(violation['Environmental Surcharge']):,.2f}
Surcharge Cap: {surcharge_cap}
Expected Base Cost: {expected_base_cost}
Allowed Surcharge Cost: {allowed_surcharge_cost}
Expected Cost: ${float(violation['Expected Cost']):,.2f}
Actual Cost: ${float(violation['Actual Cost']):,.2f}
Variance Amount: ${float(violation['Variance Amount']):,.2f}

Audit Finding:
{violation['Explanation']}

Financial Control Note:
{escalation_note} Raw materials, energy, freight, and fiber procurement represent a major manufacturing cost base; even small invoice leakage rates can create material margin exposure at network scale.

Requested Resolution:
{resolution} of ${float(violation['Variance Amount']):,.2f}, or provide a corrected invoice referencing the applicable Master Service Agreement terms.

Regards,
Georgia-Pacific Procurement Operations
Contract Compliance Team
"""


def _money_or_na(value: object) -> str:
    """Format numeric contract values as dollars or return not available."""

    try:
        return f"${float(value):,.2f}"
    except (TypeError, ValueError):
        return "Not Available"


def _report_html(violations: list[dict[str, object]]) -> str:
    """Render a simple browser report with dispute output links.

    The main consulting-style hub is generated by `gp_report_hub.py`; this
    secondary report remains available as a lightweight dispute-specific view.
    """

    rows = "".join(
        f"<tr><td>{violation['Invoice ID']}</td><td>{violation['Issue Type']}</td><td>{violation['Supplier Name']}</td><td>{violation.get('Escalation Level', 'Standard Credit Memo Request')}</td><td>${float(violation['Variance Amount']):,.2f}</td></tr>"
        for violation in violations
    )
    total = sum(float(violation["Variance Amount"]) for violation in violations)
    threshold = load_escalation_threshold()
    leakage_totals = supplier_leakage_totals(violations)
    executive_count = sum(1 for total_value in leakage_totals.values() if total_value >= threshold)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Georgia-Pacific Procurement Audit Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 0; color: #1f2933; background: #f5f7fa; }}
    header {{ background: #17412f; color: white; padding: 28px 36px; }}
    main {{ max-width: 1100px; margin: 0 auto; padding: 28px 36px; }}
    table {{ width: 100%; border-collapse: collapse; background: white; }}
    th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #e5e7eb; }}
    th {{ background: #eef4f0; }}
    .card {{ background: white; border: 1px solid #d9e2ec; border-radius: 8px; padding: 16px; margin-bottom: 16px; }}
    a {{ color: #05603a; font-weight: 700; text-decoration: none; }}
  </style>
</head>
<body>
  <header>
    <h1>Georgia-Pacific Procurement Audit Report</h1>
    <p>Contract variance detection and supplier dispute automation output.</p>
  </header>
  <main>
    <section class="card">
      <h2>Executive Summary</h2>
      <p>Total Violations: {len(violations)}</p>
      <p>Total Variance Amount: ${total:,.2f}</p>
      <p>Executive Escalation Threshold: ${threshold:,.2f}</p>
      <p>Suppliers Above Escalation Threshold: {executive_count}</p>
      <p><a href="GP_Contract_Audit_Findings.csv">Open Audit Findings.csv</a></p>
      <p><a href="GP_Dispute_Email_Drafts.md">Open Dispute Email Drafts.md</a></p>
    </section>
    <h2>Violation Summary</h2>
    <table>
      <thead><tr><th>Invoice ID</th><th>Issue Type</th><th>Supplier</th><th>Escalation Level</th><th>Variance Amount</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </main>
</body>
</html>
"""


def main() -> None:
    """Generate dispute emails and the lightweight dispute report."""

    violations = load_violations()
    write_disputes(violations)
    print(f"Generated {len(violations)} dispute email drafts.")
    print(f"Wrote {OUTPUT_DIR / 'GP_Dispute_Report.html'}")


if __name__ == "__main__":
    main()
