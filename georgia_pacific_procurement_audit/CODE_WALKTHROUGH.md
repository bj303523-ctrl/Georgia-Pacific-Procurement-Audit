# Code Walkthrough

## Purpose

This document explains the Georgia-Pacific procurement audit project at the code level. It is designed for a reviewer who wants to understand what each file does, how the scripts connect, and how the final report hub is produced.

## End-To-End Flow

The project follows a five-step workflow:

1. Generate mock procurement data.
2. Audit invoices against contract rules.
3. Draft supplier dispute documentation.
4. Build the consulting-style report hub and documentation files.
5. Generate a one-page PDF summary.

The one-command runner is:

```bash
georgia_pacific_procurement_audit/scripts/run_gp_audit.sh
```

The runner prints generated output paths by default. Use `--open` on macOS to
open the report hub after the packet is regenerated.

## Coding Files

### `gp_data_mock.py`

This file creates the input data for the project.

It generates:

- `data/gp_master_contract.json`
- `data/gp_master_contract.csv`
- `data/gp_incoming_invoices.csv`
- `data/gp_public_location_network.csv`

Business role:

This script represents the data orchestration layer. In a real company, these inputs would come from ERP/AP systems, supplier master data, contract management systems, approved market index feeds, and logistics systems. For the prototype, the script creates realistic proxy data.

Core logic:

- Defines a 75-location Georgia-Pacific operating network proxy.
- Defines commodity categories such as Southern Yellow Pine Pulpwood, Sodium Hydroxide, Sodium Chlorate, OCC, and freight lanes.
- Defines a mock Master Service Agreement.
- Defines pricing mechanisms:
  - `Index_Pegged`
  - `Moisture_Adjusted`
  - `Diesel_FSC`
- Generates mostly compliant invoices.
- Inserts intentional exceptions so the audit engine can detect realistic contract leakage.

### `gp_contract_audit.py`

This file is the deterministic rules engine.

It generates:

- `outputs/GP_Contract_Audit_Findings.csv`
- `outputs/GP_Flagged_Violations.json`

Business role:

This script performs the financial control work. It does not use AI to decide whether an invoice is wrong. It calculates expected cost, actual cost, variance amount, and variance percent from the contract terms and invoice data.

Core logic:

- Loads the mock contract.
- Loads generated invoices.
- Matches each invoice line to contract terms.
- Calculates expected cost by pricing type.
- Detects:
  - contract rate violations
  - environmental surcharge violations
  - diesel fuel surcharge matrix violations
  - moisture content billing violations
  - duplicate invoice patterns
- Adds issue-specific recommended actions.
- Writes structured audit findings for reporting and dispute generation.

### `gp_dispute_generator.py`

This file turns validated findings into supplier dispute documentation.

It generates:

- `outputs/GP_Dispute_Email_Drafts.md`
- `outputs/dispute_emails/*.md`
- `outputs/GP_Dispute_Report.html`

Business role:

This script is the action layer. It converts audit evidence into supplier-ready communication. It supports optional LLM drafting, but it also works without an API key using deterministic fallback templates.

Important design choice:

The LLM is not used to calculate financial variance. It only drafts professional language after the rules engine has already proved the exception.

Core logic:

- Loads audit violations.
- Aggregates supplier leakage over the 30-day cycle.
- Compares supplier leakage against the `$25,000` escalation threshold.
- Labels findings as either:
  - `Standard Credit Memo Request`
  - `Executive Demand for Credit Memo`
- Drafts dispute emails for each finding.

### `gp_report_hub.py`

This file builds the primary output for the project.

It generates:

- `outputs/00_GP_Procurement_Report_Hub.html`
- `outputs/00_Decision_Brief.md`
- `outputs/00_Run_Audit_Status.md`
- `outputs/01_Executive_Summary.md`
- `outputs/02_Methodology.md`
- `outputs/03_Data_Dictionary.md`
- `outputs/04_Assumptions_And_Limitations.md`
- `outputs/05_Manager_Action_Plan.md`
- clean numbered packet copies such as `02_Audit_Findings.csv` and `03_Dispute_Drafts.md`

Business role:

This script packages the project into a consulting-style report. It reads the audit results, summarizes the findings, builds visual charts, writes documentation files, and creates a single HTML hub for review.

Core logic:

- Aggregates leakage by supplier.
- Aggregates leakage by commodity.
- Aggregates leakage by violation type.
- Counts escalation types.
- Writes markdown documentation.
- Builds the final HTML hub with:
  - Report Overview
  - Diagnostics
  - Business Impact
  - Leakage By Supplier
  - Leakage By Commodity
  - Leakage By Violation Type
  - Escalation Mix
  - Recommendations
  - Implementation Roadmap
- Audit Findings
- Documentation links
- Run status summary and canonical output map

### `gp_pdf_summary.py`

This file creates the optional one-page PDF summary.

It generates:

- `outputs/Summary.pdf`

Business role:

This is a concise presentation artifact. It is useful when someone wants a quick overview without opening the full HTML hub.

Core logic:

- Loads finalized audit findings.
- Calculates headline metrics.
- Identifies top supplier, top commodity, top issue type, and largest finding.
- Writes a one-page PDF using only Python standard-library logic.

### `scripts/run_gp_audit.sh`

This script runs the entire workflow in order.

Execution order:

1. `python gp_data_mock.py`
2. `python gp_contract_audit.py`
3. `python gp_dispute_generator.py`
4. `python gp_report_hub.py`
5. `python gp_pdf_summary.py`
6. Prints the report hub, run status, and PDF summary paths

Use `georgia_pacific_procurement_audit/scripts/run_gp_audit.sh --open` to open
`outputs/00_GP_Procurement_Report_Hub.html` automatically on macOS.

## Hub Output Explanation

The main hub is:

```text
georgia_pacific_procurement_audit/outputs/00_GP_Procurement_Report_Hub.html
```

This is the primary artifact to show a reviewer. It is not just a dashboard; it is a report hub that combines the business narrative, analytics, recommendations, and supporting documents.

### Report Overview

Explains the business situation, procurement complication, central question, and solution approach.

### Metric Cards

Shows the most important summary numbers:

- invoice rows audited
- findings detected
- recoverable leakage
- suppliers above threshold

### Diagnostics

Explains the largest finding and identifies the highest exposure supplier, commodity, and issue type.

### Business Impact

Connects the audit findings to procurement cost control and margin leakage.

### Visuals

The hub includes static HTML/CSS bar charts for:

- Leakage By Supplier
- Leakage By Commodity
- Leakage By Violation Type
- Escalation Mix
- Violation Count By Type

### Procurement Control Tower Design

Shows the target operating model for a production procurement/AP workflow:

- invoice intake
- contract rule validation
- exception queue
- supplier escalation
- dispute drafting
- recovery KPI tracking

### AI Drafting Mode

LLM means large language model. In this project, the LLM is optional and is used only to draft supplier communication from validated evidence. The deterministic audit engine calculates expected cost, actual cost, variance amount, and escalation level before any AI drafting occurs.

### Recommendations

Lists the key management actions:

- recover confirmed leakage
- add pre-payment checks
- require index, FSC, and moisture documentation
- create supplier scorecards
- use AI drafting only after deterministic math confirms the issue

### Implementation Roadmap

Shows a 30-60-90 day deployment path for improving procurement controls.

### Audit Findings

Shows a concise findings table. The complete evidence is in:

```text
outputs/02_Audit_Findings.csv
```

### Documentation

Links to all supporting outputs:

- `00_Decision_Brief.md`
- `00_Run_Audit_Status.md`
- `01_Executive_Summary.md`
- `02_Audit_Findings.csv`
- `03_Dispute_Drafts.md`
- `02_Methodology.md`
- `03_Data_Dictionary.md`
- `04_Assumptions_And_Limitations.md`
- `05_Manager_Action_Plan.md`
- `08_GP_Location_Network.csv`
- `Summary.pdf`

The numbered files are the canonical final review packet. The `GP_*` files are
kept as raw automation artifacts so reviewers can trace which script produced
each intermediate output.

## Important Assumption

This is a portfolio prototype. It does not use Georgia-Pacific internal contracts, ERP data, supplier data, invoice data, or confidential pricing. The project uses mock invoices, proxy operating locations, and simulated market-index baselines to demonstrate the structure of a realistic procurement audit engine.
