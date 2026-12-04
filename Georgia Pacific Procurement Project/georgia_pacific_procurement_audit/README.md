# Georgia-Pacific Procurement Contract Audit Automation

## Overview

This project is a consulting-style procurement report for a Georgia-Pacific-style manufacturing network. It simulates supplier invoices tied to a Master Service Agreement and uses GP-relevant commodity categories, public operating-site proxies, and industrial pricing rules to detect contract pricing violations, environmental surcharge overbilling, duplicate invoices, unauthorized supplier charges, index-pegged pricing errors, diesel fuel surcharge matrix errors, and moisture-content billing leakage.

The final output is a corporate report hub that combines the executive narrative, diagnostic findings, financial impact, recommended actions, methodology, assumptions, and supplier dispute documentation.

## Script Architecture

| Script | Purpose |
| --- | --- |
| `gp_data_mock.py` | Generates a mock Master Service Agreement, public-index proxy data, diesel FSC bands, moisture-adjusted material terms, a GP location network proxy, and 50 incoming vendor invoices |
| `gp_contract_audit.py` | Audits invoices against contract terms and writes mathematically proven violation findings |
| `gp_dispute_generator.py` | Generates supplier dispute emails using optional LLM integration or fallback templates, with executive escalation when leakage exceeds the contract threshold |
| `gp_report_hub.py` | Builds the consulting-style HTML report hub, executive summary, methodology, data dictionary, assumptions, and action plan |
| `gp_pdf_summary.py` | Builds the one-page PDF summary |
| `CODE_WALKTHROUGH.md` | Explains every code file and the final report hub output |

## Operating Model

The engine separates the procurement problem into three layers:

1. Contract State: the ground-truth Master Service Agreement with fixed rates, index formulas, diesel FSC bands, moisture discount terms, surcharge caps, payment terms, and effective dates.
2. Transactional State: incoming vendor invoices with delivered quantities, billed rates, surcharge amounts, invoice totals, diesel price references, index weeks, and moisture readings.
3. Deterministic Analytics Layer: a rules engine calculates expected base cost, allowed surcharge cost, actual cost, variance amount, and variance percent. It flags only mathematically proven violations.
4. Generative Action Layer: the AI/fallback drafting engine receives the structured violation evidence and turns it into supplier-ready dispute documentation.

The LLM is not used to calculate contract compliance. The deterministic audit script performs the math; the generative layer only drafts professional communication from the evidence package.

LLM means large language model. In this project, the LLM is an optional text-generation layer that can draft supplier communication from validated audit evidence. It does not calculate expected cost, actual cost, variance amount, escalation level, or contract compliance.

## Commodity Scope

The mock contract uses high-volume commodity categories relevant to pulp, paper, building products, and packaging procurement:

| Commodity | Unit | Why It Matters |
| --- | --- | --- |
| Southern Yellow Pine Pulpwood | Green Ton | Fiber input for pulp, paper, cellulose, lumber, and building products operations |
| Sodium Hydroxide (Caustic Soda) | Dry Ton | Critical chemical input for kraft pulping |
| Sodium Chlorate | Dry Ton | Bleaching chemical used in pulp whitening processes |
| Recycled Corrugated Containers (OCC) | Ton | Recovered fiber input for recycled containerboard and packaging mills |
| Contracted Southeast Freight Lane | Mile | Transportation cost layer audited against diesel FSC bands |

## Location Network Proxy

The generator includes a 75-site public operating network proxy covering corporate, R&D, pulp, paper, cellulose, packaging, lumber, OSB, gypsum, logistics, and international sales/logistics locations. Generated invoices include:

- `Origin Location`
- `Plant Location`
- `Destination Site Type`

The location network is exported to:

```text
georgia_pacific_procurement_audit/data/gp_public_location_network.csv
```

## Industrial Pricing Rules

The contract model includes three heavy-procurement mechanisms commonly found in paper, packaging, chemical, timber, and freight sourcing:

| Rule | Business Purpose | Audit Logic |
| --- | --- | --- |
| Index-Pegged Pricing | Simulates chemical or fiber contracts tied to a public market index | Expected unit rate equals base rate plus index value times contract multiplier |
| Diesel Fuel Surcharge Matrix | Simulates freight contracts tied to DOE-style weekly diesel price bands | Authorized fuel surcharge is selected from the diesel price band and compared with the vendor-billed FSC |
| Moisture Content Adjustment | Simulates wood chip or pulp purchases paid on dry weight | Payable dry tons equal gross tons multiplied by one minus moisture percentage |

The index values are mock baselines designed to simulate sources such as Fastmarkets RISI for pulp/paper and recovered fiber or Argus-style chemical benchmarks. They are not live market quotes.

## Financial Escalation Logic

The rules engine includes a 30-day vendor leakage threshold of `$25,000`. When total recoverable leakage for a supplier exceeds that value, the dispute generator escalates the output from a standard credit memo request to an `Executive Demand for Credit Memo`.

This models a real cost-control issue in pulp and paper manufacturing: raw materials, freight, and energy can represent roughly 50% to 60% of total manufacturing costs, so even a 1% to 2% procurement leakage rate can create meaningful margin exposure across a large operating network.

## Run Order

```bash
python georgia_pacific_procurement_audit/gp_data_mock.py
python georgia_pacific_procurement_audit/gp_contract_audit.py
python georgia_pacific_procurement_audit/gp_dispute_generator.py
python georgia_pacific_procurement_audit/gp_report_hub.py
```

Or run the full workflow from the project root:

```bash
georgia_pacific_procurement_audit/scripts/run_gp_audit.sh
```

The runner prints the generated output paths by default. On macOS, use
`--open` to launch the report hub automatically:

```bash
georgia_pacific_procurement_audit/scripts/run_gp_audit.sh --open
```

Outputs are written to:

```text
georgia_pacific_procurement_audit/outputs/
```

Primary consulting case-study output:

```text
georgia_pacific_procurement_audit/outputs/00_GP_Procurement_Report_Hub.html
```

## Output Packet

| Output | Purpose |
| --- | --- |
| `00_GP_Procurement_Report_Hub.html` | Corporate packet hub with case context, diagnostic findings, financial impact, recommendations, roadmap, and file links |
| `00_Decision_Brief.md` | Executive decision request, priority actions, and 30-day success measure |
| `00_Run_Audit_Status.md` | Latest run validation summary and canonical output map |
| `01_Executive_Summary.md` | Client-ready business readout |
| `02_Audit_Findings.csv` | Canonical manager-facing structured audit findings |
| `03_Dispute_Drafts.md` | Canonical consolidated supplier dispute drafts |
| `02_Methodology.md` | Calculation logic and control methodology |
| `03_Data_Dictionary.md` | Field-level definitions |
| `04_Assumptions_And_Limitations.md` | Proxy data and deployment limitations |
| `05_Manager_Action_Plan.md` | Recovery and control recommendations |
| `08_GP_Location_Network.csv` | Public operating-network proxy used in the case model |
| `Summary.pdf` | One-page report summary |
| `CODE_WALKTHROUGH.md` | Code and output walkthrough |

The `GP_*` files remain available as raw automation artifacts from individual
scripts. Use the numbered files as the final review packet.

## Tests

Run the regression suite from the repository root:

```bash
pytest
```

The Georgia-Pacific tests regenerate the deterministic mock inputs and verify
the seeded audit controls, dispute escalation output, report hub, run status,
and PDF summary.

## Optional LLM Setup

The dispute generator works without an API key by using a deterministic professional template.

The report hub includes an AI Drafting Mode section to show the controlled design: deterministic Python proves the finding first, then the optional LLM improves supplier-facing language.

For live LLM drafting, create:

```text
georgia_pacific_procurement_audit/.env
```

With:

```text
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
ENABLE_LLM_DRAFTING=true
```
