"""Build the manager-facing report hub and documentation packet.

This script packages the audit outputs into a business-readable deliverable.
It does not recalculate compliance; it summarizes the deterministic findings
produced by `gp_contract_audit.py` and the dispute drafts produced by
`gp_dispute_generator.py`.

The output is the primary artifact a manager, recruiter, or interviewer should
open first: `outputs/00_GP_Procurement_Report_Hub.html`.
"""

from __future__ import annotations

import csv
import json
import shutil
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def load_rows(path: Path) -> list[dict[str, str]]:
    """Load a CSV file as a list of dictionaries for reporting."""

    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_contract() -> dict[str, object]:
    """Load the master contract JSON for threshold and assumption metadata."""

    return json.loads((DATA_DIR / "gp_master_contract.json").read_text(encoding="utf-8"))


def money(value: float | str) -> str:
    """Format a numeric value as dollars for executive-facing reporting."""

    return f"${float(value):,.2f}"


def pct(value: float | str) -> str:
    """Format a numeric value as a percentage."""

    return f"{float(value):,.1f}%"


def aggregate(rows: list[dict[str, str]], field: str) -> dict[str, float]:
    """Aggregate variance amount by a selected findings field.

    The report hub uses this for supplier, commodity, and issue-type charts.
    """

    totals: dict[str, float] = defaultdict(float)
    for row in rows:
        totals[row[field]] += float(row["Variance Amount"])
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))


def escalation_level(row: dict[str, str], supplier_totals: dict[str, float], threshold: float) -> str:
    """Classify a finding as standard or executive based on supplier leakage."""

    if supplier_totals[row["Supplier Name"]] >= threshold:
        return "Executive Demand for Credit Memo"
    return "Standard Credit Memo Request"


def top_finding(rows: list[dict[str, str]]) -> dict[str, str]:
    """Return the largest variance finding."""

    return max(rows, key=lambda row: float(row["Variance Amount"]))


def executive_suppliers(supplier_totals: dict[str, float], threshold: float) -> list[str]:
    """Return suppliers that cross the executive escalation threshold."""

    return [supplier for supplier, value in supplier_totals.items() if value >= threshold]


def highest_total_label(totals: dict[str, float]) -> str:
    """Return the label with the largest total value."""

    return max(totals.items(), key=lambda item: item[1])[0]


def bar_chart(title: str, totals: dict[str, float], color: str = "#1f6f4a") -> str:
    """Render a compact HTML bar chart with proportional bars.

    The chart is generated as static HTML/CSS so the report opens locally
    without a web server or JavaScript dependencies.
    """

    if not totals:
        return ""
    max_value = max(totals.values()) or 1
    bars = []
    for label, value in totals.items():
        width = max(4, (value / max_value) * 100)
        bars.append(
            f"""
            <div class="bar-row">
              <div class="bar-label">{label}</div>
              <div class="bar-track"><div class="bar-fill" style="width:{width:.1f}%; background:{color};"></div></div>
              <div class="bar-value">{money(value)}</div>
            </div>
            """
        )
    return f"""<section class="panel"><h2>{title}</h2>{''.join(bars)}</section>"""


def count_chart(title: str, counts: dict[str, int], color: str = "#6750a4") -> str:
    """Render a compact HTML bar chart for count-based metrics."""

    if not counts:
        return ""
    max_count = max(counts.values()) or 1
    bars = []
    for label, value in sorted(counts.items(), key=lambda item: item[1], reverse=True):
        width = max(4, (value / max_count) * 100)
        bars.append(
            f"""
            <div class="bar-row">
              <div class="bar-label">{label}</div>
              <div class="bar-track"><div class="bar-fill" style="width:{width:.1f}%; background:{color};"></div></div>
              <div class="bar-value">{value}</div>
            </div>
            """
        )
    return f"""<section class="panel"><h2>{title}</h2>{''.join(bars)}</section>"""


def write_markdown_packet(
    findings: list[dict[str, str]],
    invoices: list[dict[str, str]],
    locations: list[dict[str, str]],
    supplier_totals: dict[str, float],
    commodity_totals: dict[str, float],
    issue_totals: dict[str, float],
    threshold: float,
) -> None:
    """Write executive summary, methodology, dictionary, and assumptions files.

    These files form the documentation library linked at the bottom of the hub.
    They give non-technical readers the business context and give technical
    reviewers enough methodology to reproduce the logic.
    """

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    total_leakage = sum(float(row["Variance Amount"]) for row in findings)
    largest = top_finding(findings)
    escalated_suppliers = executive_suppliers(supplier_totals, threshold)
    highest_supplier = highest_total_label(supplier_totals)
    highest_commodity = highest_total_label(commodity_totals)
    highest_issue = highest_total_label(issue_totals)

    (OUTPUT_DIR / "01_Executive_Summary.md").write_text(
        f"""# Executive Summary

## Case Context

Georgia-Pacific-style manufacturing networks depend on high-volume raw materials, chemical inputs, recovered fiber, and freight services. Because these purchases are often governed by index formulas, fuel surcharge matrices, and moisture-adjusted billing terms, small invoice errors can become meaningful margin leakage when repeated across a large mill network.

This report evaluates how an automated procurement audit engine can identify contract leakage, quantify recoverable value, and generate supplier-ready dispute documentation.

## Diagnostic Results

- Invoice Rows Audited: {len(invoices)}
- Findings Detected: {len(findings)}
- Recoverable Leakage Identified: {money(total_leakage)}
- Executive Escalation Threshold: {money(threshold)}
- Suppliers Above Threshold: {len(escalated_suppliers)}
- Location Network Proxy Size: {len(locations)} sites
- Highest Exposure Supplier: {highest_supplier}
- Highest Exposure Commodity: {highest_commodity}
- Highest Exposure Issue Type: {highest_issue}

## Priority Finding

The largest exposure is invoice `{largest['Invoice ID']}` from `{largest['Supplier Name']}` for `{largest['Item Description']}`. The engine identified `{largest['Issue Type']}` with recoverable leakage of {money(largest['Variance Amount'])}.

## Executive Recommendation

Management should prioritize credit recovery from suppliers above the 30-day leakage threshold, institutionalize pre-payment validation for formula-based commodities, and create a recurring leakage review cadence for strategic suppliers.

The recommended operating model is a three-layer control: deterministic invoice math, exception-based supplier escalation, and generative drafting for dispute documentation.

## Control Tower Design

The recommended production design is a procurement control tower that converts invoice review from manual sampling into repeatable exception management:

1. Supplier invoice intake captures invoice, item, quantity, rate, surcharge, index week, fuel band, and moisture documentation.
2. Contract rule validation compares each invoice line with the approved MSA terms and pricing formulas.
3. Exception queue routes only proven variances to procurement and AP reviewers.
4. Supplier escalation groups leakage by vendor and applies the 30-day executive threshold.
5. Dispute drafting turns validated evidence into supplier-ready credit memo requests.
6. Recovery KPI tracking measures recovered value and recurrence reduction by supplier.

## AI Drafting Mode

The AI layer is intentionally narrow. It receives structured audit evidence after the deterministic rules engine has calculated the variance. It can improve tone, clarity, and supplier-facing language, but it does not decide whether a violation exists and does not calculate recoverable leakage.

The project remains reproducible without an API key because the fallback template produces deterministic dispute drafts. Optional LLM drafting can be enabled only when `ENABLE_LLM_DRAFTING=true` and `OPENAI_API_KEY` is configured.
""",
        encoding="utf-8",
    )

    (OUTPUT_DIR / "00_Decision_Brief.md").write_text(
        f"""# Decision Brief

## Decision Needed

Approve a 30-day procurement/AP control sprint focused on recovering confirmed supplier leakage and preventing repeat invoice exceptions in formula-based commodity categories.

## Financial Exposure

- Recoverable Leakage Identified: {money(total_leakage)}
- Findings Detected: {len(findings)}
- Suppliers With Findings: {len(supplier_totals)}
- Suppliers Above Executive Threshold: {len(escalated_suppliers)}
- Executive Escalation Threshold: {money(threshold)}

## Priority Supplier Actions

- Highest Exposure Supplier: {highest_supplier}
- Highest Exposure Commodity: {highest_commodity}
- Highest Exposure Issue Type: {highest_issue}
- Largest Finding: `{largest['Invoice ID']}` for {money(largest['Variance Amount'])}

## Recommended Management Action

1. Direct procurement to request credit memos from suppliers above the escalation threshold.
2. Require AP to hold invoice lines with unsupported index, diesel FSC, surcharge, or moisture documentation.
3. Assign contract owners to validate formula logic for the highest-risk supplier/item pairs.
4. Track recovered value and repeat exceptions as supplier governance KPIs.

## 30-Day Success Measure

The control sprint is successful if confirmed leakage is converted into supplier credit memo requests, repeat exceptions are assigned to contract owners, and the exception queue becomes a pre-payment control rather than a post-payment sampling exercise.
""",
        encoding="utf-8",
    )

    (OUTPUT_DIR / "02_Methodology.md").write_text(
        """# Methodology

## Report Design

The analysis compares two commercial realities: what the contract permits and what the supplier invoice billed. The engine treats the contract as the source of truth and the invoice as the transaction to be audited.

## Contract State

The contract state represents negotiated procurement terms: commodity code, unit of measure, pricing type, base rate, index reference, diesel fuel surcharge matrix, moisture adjustment terms, environmental surcharge cap, payment terms, and escalation threshold.

## Transactional State

The transactional state represents incoming invoice data: supplier, origin, destination, commodity, quantity, billed rate, surcharge, index week, diesel price, moisture content, billed dry tons, invoice total, and invoice notes.

## Deterministic Rules Engine

The rules engine performs the math before any generative AI drafting occurs. It calculates expected cost, actual cost, variance amount, and variance percentage for each invoice line.

### Index-Pegged Pricing

Expected Unit Rate = Base Rate + (Index Value x Contract Multiplier)

The engine flags a contract rate violation when the billed unit rate exceeds the expected index-pegged unit rate.

### Diesel Fuel Surcharge Matrix

The engine selects the authorized fuel surcharge percentage from the diesel price band. If the vendor-billed FSC exceeds the authorized band, the invoice is flagged.

### Moisture Content Adjustment

Payable Dry Tons = Gross Tons x (1 - Moisture Content Percentage)

The engine flags a moisture billing violation when the vendor bills gross delivered weight instead of payable dry weight.

### Duplicate Detection

The engine fingerprints supplier, contract, plant, item, quantity, billed rate, surcharge, and invoice total. Repeated patterns marked as duplicate tests are isolated as duplicate billing findings.

### Escalation Logic

Supplier leakage is aggregated across the 30-day invoice cycle. If supplier leakage exceeds the threshold, dispute output escalates from a standard credit memo request to an Executive Demand for Credit Memo.

## Generative Action Layer

After the deterministic engine identifies a finding, the drafting layer converts the structured evidence into supplier-ready dispute documentation. The language model is optional and is not responsible for financial calculations.

## AI Drafting Guardrails

- Deterministic Python calculates expected cost, actual cost, variance amount, and escalation level.
- The drafting layer receives already-validated evidence.
- Offline fallback templates remain the default path for reproducible demos and tests.
- Optional LLM mode is used only to improve supplier communication quality.
- The report clearly separates audit judgment from drafting assistance.
""",
        encoding="utf-8",
    )

    (OUTPUT_DIR / "03_Data_Dictionary.md").write_text(
        """# Data Dictionary

| Field | Meaning |
| --- | --- |
| Invoice ID | Unique supplier invoice identifier |
| Supplier Name | Vendor issuing the invoice |
| Origin Location | Supplier or logistics origin proxy |
| Plant Location | GP destination location proxy |
| Destination Site Type | Facility type receiving the material or service |
| Item Code | Contracted commodity or freight service code |
| Item Description | Business-readable commodity description |
| Pricing Type | Contract formula type: index-pegged, diesel FSC, moisture-adjusted, or fixed-rate |
| Quantity | Payable invoice quantity used in audit math |
| Billed Rate | Unit rate billed by the supplier |
| Contract Rate | Expected unit rate calculated from the contract |
| Environmental Surcharge | Per-unit environmental or handling surcharge billed by supplier |
| Surcharge Cap | Maximum allowable surcharge under contract terms |
| Expected Base Cost | Quantity multiplied by expected contract rate |
| Allowed Surcharge Cost | Maximum allowable surcharge cost |
| Expected Cost | Expected base cost plus allowed surcharge cost |
| Actual Cost | Supplier-billed cost evaluated by the engine |
| Variance Amount | Recoverable leakage amount |
| Variance Percent | Variance divided by expected cost |
| Contract Clause Breached | Contract rule connected to the finding |
| Explanation | Plain-English reason the invoice was flagged |
| Recommended Action | Procurement action suggested by the engine |
""",
        encoding="utf-8",
    )

    (OUTPUT_DIR / "04_Assumptions_And_Limitations.md").write_text(
        """# Assumptions And Limitations

## Assumptions

- The project uses mock invoices and a mock Master Service Agreement.
- Commodity categories are selected to resemble high-volume GP procurement categories.
- The 75-site location file is a public operating-network proxy provided for portfolio demonstration.
- Index values are simulated baselines inspired by industrial benchmark structures such as pulp/paper, recovered fiber, and chemical indices.
- The diesel fuel surcharge matrix is modeled after DOE-style weekly on-highway diesel price banding.
- The leakage threshold is set at $25,000 for demonstration of escalation logic.

## Limitations

- The project does not use GP internal ERP, procurement, AP, contract, or supplier master data.
- It does not access paid commodity indices such as Fastmarkets RISI or Argus.
- It does not represent Georgia-Pacific's actual supplier contracts, actual prices, actual invoice volume, or actual operational exposure.
- The LLM layer is optional and is used only for drafting communication, not for calculating financial variance.

## Real Deployment Path

In a production deployment, the mock CSV files would be replaced by ERP/AP invoice tables, contract lifecycle management data, supplier master data, approved index feeds, and a controlled workflow for credit memo recovery.

## Consulting Interpretation

The findings should be interpreted as a proof of capability rather than a statement about Georgia-Pacific's actual suppliers or internal controls. The case demonstrates how a procurement control tower could combine deterministic analytics and generative documentation to reduce contract leakage.
""",
        encoding="utf-8",
    )

    action_rows = "\n".join(
        f"- {supplier}: recover {money(value)} and {'escalate to executive credit memo demand' if value >= threshold else 'process standard credit memo request'}."
        for supplier, value in supplier_totals.items()
    )
    (OUTPUT_DIR / "05_Manager_Action_Plan.md").write_text(
        f"""# Manager Action Plan

## Immediate Recovery Actions

{action_rows}

## Control Improvements

- Load index-pegged formula checks into pre-payment validation.
- Require diesel price week and authorized FSC band on freight invoices.
- Require moisture certificates for pulpwood and wood-fiber deliveries.
- Run duplicate invoice fingerprinting before payment release.
- Track supplier leakage over a rolling 30-day cycle and auto-escalate repeat offenders.

## 30-60-90 Day Roadmap

### First 30 Days

- Validate supplier contract formulas and map them to invoice fields.
- Run the audit against recent invoice history.
- Recover confirmed leakage through credit memo requests.

### Days 31-60

- Add pre-payment exception workflows for high-volume commodity categories.
- Standardize required invoice fields for index week, fuel surcharge band, and moisture documentation.
- Create supplier scorecards for recurring non-compliance.

### Days 61-90

- Integrate the audit logic with ERP/AP workflows.
- Automate escalation routing for suppliers over the leakage threshold.
- Track recovered value and recurrence reduction as procurement KPIs.

## Expected Business Value

The engine converts invoice review from manual sampling into repeatable control automation. It protects margin by identifying leakage before or shortly after payment and by converting findings into supplier-ready recovery documentation.
""",
        encoding="utf-8",
    )

def write_numbered_packet_files() -> None:
    """Create clean numbered copies for the final documentation packet.

    The pipeline keeps technical filenames for raw generation and creates
    polished numbered filenames for the manager-facing report library.
    """

    packet_copies = {
        "GP_Contract_Audit_Findings.csv": "02_Audit_Findings.csv",
        "GP_Dispute_Email_Drafts.md": "03_Dispute_Drafts.md",
        "../data/gp_public_location_network.csv": "08_GP_Location_Network.csv",
    }
    for source_name, target_name in packet_copies.items():
        source = (OUTPUT_DIR / source_name).resolve() if not source_name.startswith("../") else (OUTPUT_DIR / source_name).resolve()
        target = OUTPUT_DIR / target_name
        if source.exists():
            shutil.copyfile(source, target)


def write_run_status(
    findings: list[dict[str, str]],
    invoices: list[dict[str, str]],
    locations: list[dict[str, str]],
    supplier_totals: dict[str, float],
    issue_totals: dict[str, float],
    threshold: float,
) -> None:
    """Write a concise validation summary for the latest generated packet."""

    total_leakage = sum(float(row["Variance Amount"]) for row in findings)
    escalated_suppliers = executive_suppliers(supplier_totals, threshold)
    issue_lines = "\n".join(f"- {issue}: {money(value)}" for issue, value in issue_totals.items())
    supplier_lines = "\n".join(f"- {supplier}: {money(value)}" for supplier, value in supplier_totals.items())
    outputs = [
        ("00_GP_Procurement_Report_Hub.html", "Primary consulting report hub"),
        ("00_Decision_Brief.md", "Executive decision request and 30-day action brief"),
        ("00_Run_Audit_Status.md", "Latest run validation summary"),
        ("01_Executive_Summary.md", "Executive narrative and recommendation"),
        ("02_Audit_Findings.csv", "Canonical manager-facing audit evidence"),
        ("03_Dispute_Drafts.md", "Canonical consolidated supplier dispute drafts"),
        ("04_Assumptions_And_Limitations.md", "Proxy data and deployment limitations"),
        ("05_Manager_Action_Plan.md", "Recovery and control roadmap"),
        ("08_GP_Location_Network.csv", "Public operating-network proxy"),
        ("Summary.pdf", "One-page PDF summary"),
        ("GP_Contract_Audit_Findings.csv", "Raw audit engine findings copy"),
        ("GP_Flagged_Violations.json", "Structured automation evidence"),
        ("GP_Dispute_Email_Drafts.md", "Raw dispute generator output copy"),
        ("GP_Dispute_Report.html", "Dispute-specific browser report"),
    ]
    output_lines = "\n".join(f"- `{name}`: {description}" for name, description in outputs)

    (OUTPUT_DIR / "00_Run_Audit_Status.md").write_text(
        f"""# Run Audit Status

## Latest Validation Summary

- Invoice Rows Audited: {len(invoices)}
- Location Network Rows: {len(locations)}
- Findings Detected: {len(findings)}
- Recoverable Leakage Identified: {money(total_leakage)}
- Suppliers With Findings: {len(supplier_totals)}
- Suppliers Above Escalation Threshold: {len(escalated_suppliers)}
- Executive Escalation Threshold: {money(threshold)}

## Leakage By Issue Type

{issue_lines}

## Leakage By Supplier

{supplier_lines}

## Output Naming

Use the numbered files for the final review packet. The `GP_*` files remain as raw automation artifacts so it is clear which script produced them.

{output_lines}
""",
        encoding="utf-8",
    )


def write_report_hub(
    findings: list[dict[str, str]],
    invoices: list[dict[str, str]],
    locations: list[dict[str, str]],
    supplier_totals: dict[str, float],
    commodity_totals: dict[str, float],
    issue_totals: dict[str, float],
    threshold: float,
) -> None:
    """Write the HTML report hub for corporate review.

    The hub combines executive narrative, KPI cards, visual diagnostics,
    recommendations, audit evidence, and documentation links into one local
    browser artifact.
    """

    total_leakage = sum(float(row["Variance Amount"]) for row in findings)
    largest = top_finding(findings)
    highest_supplier = highest_total_label(supplier_totals)
    highest_commodity = highest_total_label(commodity_totals)
    highest_issue = highest_total_label(issue_totals)
    issue_counts: dict[str, int] = defaultdict(int)
    escalation_counts: dict[str, int] = defaultdict(int)
    supplier_escalation_count = 0
    for supplier, value in supplier_totals.items():
        if value >= threshold:
            supplier_escalation_count += 1
    for row in findings:
        issue_counts[row["Issue Type"]] += 1
        escalation_counts[escalation_level(row, supplier_totals, threshold)] += 1

    # Render findings as a concise executive table instead of exposing every
    # audit field in the main page. Full evidence remains in the CSV.
    finding_rows = "\n".join(
        f"""
        <tr>
          <td>{row['Invoice ID']}</td>
          <td>{row['Supplier Name']}</td>
          <td>{row['Item Description']}</td>
          <td>{row['Issue Type']}</td>
          <td>{escalation_level(row, supplier_totals, threshold)}</td>
          <td>{money(row['Variance Amount'])}</td>
        </tr>
        """
        for row in findings
    )

    # Pre-render simple visual diagnostics so the hub is self-contained.
    supplier_chart = bar_chart("Leakage By Supplier", supplier_totals, "#1f6f4a")
    commodity_chart = bar_chart("Leakage By Commodity", commodity_totals, "#7c4a03")
    issue_chart = bar_chart("Leakage By Violation Type", issue_totals, "#7f1d1d")
    escalation_chart = count_chart("Escalation Mix", dict(escalation_counts), "#31547a")
    issue_count_chart = count_chart("Violation Count By Type", dict(issue_counts), "#5b5f97")

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Georgia-Pacific Procurement Report</title>
  <style>
    :root {{
      --ink: #1f2933;
      --muted: #5f6c7b;
      --line: #d9e2ec;
      --panel: #ffffff;
      --bg: #f4f6f5;
      --green: #17412f;
      --gold: #a66f00;
    }}
    body {{ margin: 0; font-family: Arial, sans-serif; color: var(--ink); background: var(--bg); }}
    header {{ background: var(--green); color: white; padding: 30px 42px; }}
    header h1 {{ margin: 0 0 8px; font-size: 30px; }}
    header p {{ margin: 0; color: #dce8df; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 28px 36px 44px; }}
    .grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 18px; }}
    .case-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-bottom: 18px; }}
    .metric, .panel {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 16px; }}
    .metric span {{ display: block; color: var(--muted); font-size: 13px; margin-bottom: 8px; }}
    .metric strong {{ font-size: 22px; }}
    .panel {{ margin-bottom: 18px; }}
    h2 {{ margin: 0 0 12px; font-size: 20px; }}
    h3 {{ margin: 18px 0 8px; font-size: 16px; }}
    p {{ line-height: 1.5; }}
    .bar-row {{ display: grid; grid-template-columns: 240px 1fr 110px; gap: 12px; align-items: center; margin: 10px 0; }}
    .bar-label {{ font-size: 13px; color: var(--ink); }}
    .bar-track {{ height: 12px; background: #e7ecea; border-radius: 999px; overflow: hidden; }}
    .bar-fill {{ height: 100%; border-radius: 999px; }}
    .bar-value {{ font-weight: 700; font-size: 13px; text-align: right; }}
    table {{ width: 100%; border-collapse: collapse; background: white; }}
    th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #e5e7eb; font-size: 13px; vertical-align: top; }}
    th {{ background: #edf3ef; color: #26352d; }}
    a {{ color: #075e43; font-weight: 700; text-decoration: none; }}
    .links {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
    .link-card {{ background: #f8faf9; border: 1px solid var(--line); border-radius: 8px; padding: 12px; }}
    .note {{ color: var(--muted); font-size: 13px; }}
    .pill {{ display: inline-block; background: #eef4f0; color: #17412f; border: 1px solid #c8d8cf; border-radius: 999px; padding: 5px 9px; font-size: 12px; font-weight: 700; margin: 0 6px 6px 0; }}
    .callout {{ border-left: 4px solid var(--gold); background: #fffaf0; padding: 12px 14px; margin-top: 12px; }}
    .flow-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }}
    .flow-step {{ background: #f8faf9; border: 1px solid var(--line); border-radius: 8px; padding: 14px; }}
    .flow-step span {{ display: inline-block; color: #075e43; font-weight: 700; font-size: 12px; margin-bottom: 6px; text-transform: uppercase; letter-spacing: .04em; }}
    .flow-step strong {{ display: block; margin-bottom: 6px; }}
    .ai-grid {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 14px; }}
    .evidence-box {{ background: #f8faf9; border: 1px solid var(--line); border-radius: 8px; padding: 14px; }}
    ol {{ margin: 0; padding-left: 20px; line-height: 1.55; }}
    @media (max-width: 850px) {{
      .grid {{ grid-template-columns: 1fr 1fr; }}
      .case-grid {{ grid-template-columns: 1fr; }}
      .flow-grid, .ai-grid {{ grid-template-columns: 1fr; }}
      .bar-row {{ grid-template-columns: 1fr; gap: 5px; }}
      .bar-value {{ text-align: left; }}
      .links {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Georgia-Pacific Procurement Report</h1>
    <p>Consulting-style diagnostic for contract compliance, supplier leakage recovery, and dispute automation.</p>
  </header>
  <main>
    <section class="panel">
      <h2>Report Overview</h2>
      <p><strong>Situation:</strong> Georgia-Pacific-style manufacturing operations depend on high-volume commodities such as Southern Yellow Pine pulpwood, caustic soda, sodium chlorate, recovered corrugated fiber, and contracted freight lanes.</p>
      <p><strong>Complication:</strong> These categories often rely on index-pegged pricing, diesel fuel surcharge matrices, and moisture-adjusted billing. When invoice controls are manual, small formula errors can leak margin across the supplier base.</p>
      <p><strong>Question:</strong> How can procurement identify overbilling quickly, quantify recoverable value, and generate supplier-ready dispute documentation?</p>
      <p><strong>Answer:</strong> Use a deterministic contract audit engine to calculate leakage, then use a generative drafting layer to convert validated findings into dispute documentation.</p>
      <div>
        <span class="pill">Procurement Controls</span>
        <span class="pill">Contract Compliance</span>
        <span class="pill">Cost Leakage</span>
        <span class="pill">Generative AI Workflow</span>
      </div>
    </section>

    <section class="grid">
      <div class="metric"><span>Invoice Rows Audited</span><strong>{len(invoices)}</strong></div>
      <div class="metric"><span>Findings Detected</span><strong>{len(findings)}</strong></div>
      <div class="metric"><span>Recoverable Leakage</span><strong>{money(total_leakage)}</strong></div>
      <div class="metric"><span>Suppliers Above Threshold</span><strong>{supplier_escalation_count}</strong></div>
    </section>

    <section class="panel">
      <h2>Diagnostics</h2>
      <p>The audit engine reviewed Georgia-Pacific-style invoice activity across strategic raw material and freight categories. It identified {len(findings)} mathematically supported findings with {money(total_leakage)} in recoverable leakage. The largest issue is invoice <strong>{largest['Invoice ID']}</strong>, where <strong>{largest['Supplier Name']}</strong> billed <strong>{largest['Item Description']}</strong> in a way that triggered <strong>{largest['Issue Type']}</strong>, creating {money(largest['Variance Amount'])} in recoverable exposure.</p>
      <div class="case-grid">
        <div>
          <h3>Key Exposure Areas</h3>
          <p>Highest Exposure Supplier: <strong>{highest_supplier}</strong></p>
          <p>Highest Exposure Commodity: <strong>{highest_commodity}</strong></p>
          <p>Highest Exposure Issue Type: <strong>{highest_issue}</strong></p>
        </div>
        <div>
          <h3>Consulting Interpretation</h3>
          <p>The audit indicates that formula-based commodities and moisture-adjusted fiber purchases are the clearest places to strengthen pre-payment controls.</p>
        </div>
      </div>
      <p class="note">The LLM layer is used for dispute drafting only. All financial findings are calculated by deterministic contract rules.</p>
    </section>

    <section class="panel">
      <h2>Business Impact</h2>
      <p>Raw materials, freight, and energy-adjacent inputs can represent a major share of pulp and paper manufacturing cost. A leakage rate that appears small at the invoice level can become material across a multi-site manufacturing network.</p>
      <div class="callout"><strong>Consulting takeaway:</strong> The value is not just the one-time recovery amount. The larger opportunity is embedding formula validation before payment release so recurrence is reduced.</div>
    </section>

    {supplier_chart}
    {commodity_chart}
    {issue_chart}
    {escalation_chart}
    {issue_count_chart}

    <section class="panel">
      <h2>Procurement Control Tower Design</h2>
      <p>This design shows how the prototype would operate in a real procurement/AP environment. The goal is to move from manual invoice sampling to repeatable exception management and recovery tracking.</p>
      <div class="flow-grid">
        <div class="flow-step"><span>Step 1</span><strong>Invoice Intake</strong><p class="note">Capture supplier, item, quantity, billed rate, surcharge, index week, diesel band, moisture data, and destination site.</p></div>
        <div class="flow-step"><span>Step 2</span><strong>Contract Rule Validation</strong><p class="note">Compare each line against MSA formulas for index pricing, FSC matrices, surcharge caps, and moisture-adjusted billing.</p></div>
        <div class="flow-step"><span>Step 3</span><strong>Exception Queue</strong><p class="note">Route only mathematically proven variances to procurement and AP reviewers with evidence attached.</p></div>
        <div class="flow-step"><span>Step 4</span><strong>Supplier Escalation</strong><p class="note">Aggregate leakage by vendor and apply the 30-day {money(threshold)} executive threshold.</p></div>
        <div class="flow-step"><span>Step 5</span><strong>Dispute Drafting</strong><p class="note">Generate supplier-ready credit memo requests from validated audit evidence.</p></div>
        <div class="flow-step"><span>Step 6</span><strong>Recovery KPI</strong><p class="note">Track recovered value, recurrence reduction, and supplier non-compliance trends.</p></div>
      </div>
    </section>

    <section class="panel">
      <h2>AI Drafting Mode</h2>
      <p>The AI layer is deliberately limited to communication. The rules engine calculates the finding first; the drafting layer then converts validated evidence into supplier-facing language.</p>
      <div class="ai-grid">
        <div class="evidence-box">
          <h3>Deterministic Evidence Package</h3>
          <p><strong>Invoice:</strong> {largest['Invoice ID']}</p>
          <p><strong>Supplier:</strong> {largest['Supplier Name']}</p>
          <p><strong>Issue:</strong> {largest['Issue Type']}</p>
          <p><strong>Recoverable Variance:</strong> {money(largest['Variance Amount'])}</p>
          <p class="note">These values are calculated by Python before any drafting step runs.</p>
        </div>
        <div class="evidence-box">
          <h3>Drafting Guardrails</h3>
          <ol>
            <li>AI does not calculate expected cost, actual cost, variance, or escalation.</li>
            <li>Fallback templates remain the default for reproducibility.</li>
            <li>Optional LLM mode is enabled only with project-local environment settings.</li>
            <li>Every draft cites the exact contract evidence and requested credit memo amount.</li>
          </ol>
        </div>
      </div>
      <div class="callout"><strong>AI takeaway:</strong> This is controlled generative automation. The model can improve tone and clarity, but financial judgment stays in deterministic audit logic.</div>
    </section>

    <section class="panel">
      <h2>Recommendations</h2>
      <ol>
        <li>Recover confirmed leakage from suppliers above the {money(threshold)} executive escalation threshold.</li>
        <li>Convert index, FSC, and moisture rules into automated pre-payment checks.</li>
        <li>Require supporting invoice fields for index week, diesel price band, and moisture documentation.</li>
        <li>Build recurring supplier leakage scorecards for strategic procurement review.</li>
        <li>Use generative drafting only after deterministic math confirms the exception.</li>
      </ol>
    </section>

    <section class="panel">
      <h2>Implementation Roadmap</h2>
      <div class="case-grid">
        <div>
          <h3>First 30 Days</h3>
          <p>Validate formulas, map invoice fields, run historical audit, and issue credit memo requests.</p>
        </div>
        <div>
          <h3>Days 31-60</h3>
          <p>Add pre-payment exception controls, standardize required supplier invoice fields, and create supplier scorecards.</p>
        </div>
        <div>
          <h3>Days 61-90</h3>
          <p>Integrate with ERP/AP workflows, automate escalation routing, and track recovered value as a procurement KPI.</p>
        </div>
        <div>
          <h3>Operating Model</h3>
          <p>Contract rules engine plus exception workflow plus supplier-ready dispute documentation.</p>
        </div>
      </div>
    </section>

    <section class="panel">
      <h2>Audit Findings</h2>
      <table>
        <thead>
          <tr><th>Invoice ID</th><th>Supplier</th><th>Commodity</th><th>Issue Type</th><th>Escalation Level</th><th>Variance</th></tr>
        </thead>
        <tbody>{finding_rows}</tbody>
      </table>
    </section>

    <section class="panel">
      <h2>Documentation</h2>
      <p>This section contains the executive narrative, audit evidence, supplier-facing dispute output, methodology, assumptions, and manager action plan needed to review the report end to end.</p>
      <div class="links">
        <div class="link-card"><a href="00_Decision_Brief.md">00_Decision_Brief.md</a><p class="note">Executive decision request, priority actions, and 30-day success measure.</p></div>
        <div class="link-card"><a href="00_Run_Audit_Status.md">00_Run_Audit_Status.md</a><p class="note">Latest run validation summary and canonical output map.</p></div>
        <div class="link-card"><a href="01_Executive_Summary.md">01_Executive_Summary.md</a><p class="note">Client-ready case summary and recommendation.</p></div>
        <div class="link-card"><a href="02_Audit_Findings.csv">02_Audit_Findings.csv</a><p class="note">Line-level evidence supporting the diagnostic.</p></div>
        <div class="link-card"><a href="03_Dispute_Drafts.md">03_Dispute_Drafts.md</a><p class="note">Supplier-ready recovery documentation.</p></div>
        <div class="link-card"><a href="02_Methodology.md">04_Methodology.md</a><p class="note">Calculation logic and audit methodology.</p></div>
        <div class="link-card"><a href="03_Data_Dictionary.md">05_Data_Dictionary.md</a><p class="note">Field definitions for reproducibility.</p></div>
        <div class="link-card"><a href="04_Assumptions_And_Limitations.md">06_Assumptions_And_Limitations.md</a><p class="note">Proxy data, limits, and real deployment path.</p></div>
        <div class="link-card"><a href="05_Manager_Action_Plan.md">07_Manager_Action_Plan.md</a><p class="note">Recovery actions and implementation roadmap.</p></div>
        <div class="link-card"><a href="08_GP_Location_Network.csv">08_GP_Location_Network.csv</a><p class="note">Operating network proxy used in the case model.</p></div>
        <div class="link-card"><a href="Summary.pdf">09_Summary.pdf</a><p class="note">Brief report summary for quick review or discussion.</p></div>
        <div class="link-card"><a href="../CODE_WALKTHROUGH.md">10_CODE_WALKTHROUGH.md</a><p class="note">Code file summary and hub output explanation.</p></div>
      </div>
    </section>
  </main>
</body>
</html>
"""
    (OUTPUT_DIR / "00_GP_Procurement_Report_Hub.html").write_text(html, encoding="utf-8")


def main() -> None:
    """Build the report hub and markdown documentation packet."""

    findings = load_rows(OUTPUT_DIR / "GP_Contract_Audit_Findings.csv")
    invoices = load_rows(DATA_DIR / "gp_incoming_invoices.csv")
    locations = load_rows(DATA_DIR / "gp_public_location_network.csv")
    contract = load_contract()
    threshold = float(contract["financial_thresholds"]["vendor_escalation_threshold"])

    supplier_totals = aggregate(findings, "Supplier Name")
    commodity_totals = aggregate(findings, "Item Description")
    issue_totals = aggregate(findings, "Issue Type")

    write_markdown_packet(findings, invoices, locations, supplier_totals, commodity_totals, issue_totals, threshold)
    write_numbered_packet_files()
    write_run_status(findings, invoices, locations, supplier_totals, issue_totals, threshold)
    write_report_hub(findings, invoices, locations, supplier_totals, commodity_totals, issue_totals, threshold)
    print(f"Wrote {OUTPUT_DIR / '00_GP_Procurement_Report_Hub.html'}")
    print(f"Wrote {OUTPUT_DIR / '00_Run_Audit_Status.md'}")


if __name__ == "__main__":
    main()
