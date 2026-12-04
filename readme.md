
# Georgia-Pacific Procurement & Contract Audit Engine

An automated procurement compliance, invoice auditing, and vendor dispute-generation prototype evaluating contract adherence, financial leakage, and billing anomalies across a simulated forestry and manufacturing supply network.


<img width="1440" height="722" alt="Screenshot 2026-12-04 at 3 31 04 PM" src="https://github.com/user-attachments/assets/e1ff35b0-5c31-442d-9784-21b67201cb32" />

## Procurement Report

[**Launch Live Interactive Portal →**](https://bj303523-ctrl.github.io/Georgia-Pacific-Procurement-Audit/georgia_pacific_procurement_audit/outputs/00_GP_Procurement_Report_Hub.html](https://bj303523-ctrl.github.io/Georgia-Pacific-Procurement-Audit/georgia_pacific_procurement_audit/outputs/00_GP_Procurement_Report_Hub.html)
## Project Overview

This project is a Python-based procurement audit and contract compliance engine built around Georgia-Pacific's forestry, timber, and mill supply chain operations. It cross-references incoming vendor invoices against master contract terms, diesel fuel surcharge matrices, moisture content thresholds, and public facility network data to detect financial leakage and automate vendor dispute resolution.

The engine produces an interactive executive report hub, line-item audit findings, structured violation logs, manager action plans, printable PDF briefings, and ready-to-send vendor dispute drafts.

This is a synthetic-data and public-network audit prototype. It does not claim access to Georgia-Pacific internal ERP, SAP, vendor master, or proprietary contract systems.

## Description

Built a Python-based procurement contract audit and dispute automation engine for a Georgia-Pacific mill and timber supply network simulation, validating incoming vendor invoices against contractual rate schedules, fuel index tiers, moisture weight deductions, and environmental fee rules to quantify financial leakage and generate executive reporting and vendor dispute notices.

## Business Question

The project is designed to answer:

> Which vendor invoices and contract categories are generating preventable financial leakage across mill and forestry operations, and what immediate dispute and recovery actions should procurement leadership prioritize?

## Architecture

```text
Contract, Invoice & Network Inputs
  Master Contracts (JSON/CSV) | Incoming Invoices (CSV) | Facility Network (CSV)
        |
        v
Synthetic Data & Ingestion Layer
  georgia_pacific_procurement_audit/gp_data_mock.py
        |
        v
Contract Compliance & Rule Engine
  gp_contract_audit.py | procurement_auditor/audit.py
        |
        v
Dispute & LLM Drafting Layer
  gp_dispute_generator.py | procurement_auditor/llm.py
        |
        v
Executive Outputs
  Interactive HTML Report Hub | PDF Brief | Audit CSVs | Vendor Dispute Drafts
```

## Audit Rules & Data Inputs

| Category | Source / Module | Type | Purpose |
| --- | --- | --- | --- |
| Master Contracts | `gp_master_contract.json` / `.csv` | Synthetic | Agreed unit rates, fuel matrices, moisture limits, and fee rules |
| Incoming Invoices | `gp_incoming_invoices.csv` | Synthetic | Line-item vendor billing records across facilities and materials |
| Facility Network | `gp_public_location_network.csv` | Public / Proxy | Georgia-Pacific mill, packaging, and distribution facility context |
| Contract Rate Check | `gp_contract_audit.py` | Rule Engine | Flags unit price overcharges exceeding contracted rates |
| Fuel Surcharge Matrix | `gp_contract_audit.py` | Rule Engine | Validates diesel surcharges against contractual index brackets |
| Moisture Content Check | `gp_contract_audit.py` | Rule Engine | Detects raw timber/fiber invoices violating moisture weight deductions |
| Environmental & Freight | `gp_contract_audit.py` | Rule Engine | Identifies unauthorized pass-through environmental or freight surcharges |
| Duplicate & Currency | `gp_contract_audit.py` / `audit.py` | Rule Engine | Catches duplicate invoice patterns, missing contracts, and currency mismatches |

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp georgia_pacific_procurement_audit/.env.example georgia_pacific_procurement_audit/.env
cd georgia_pacific_procurement_audit
bash scripts/run_gp_audit.sh
```

The pipeline generates synthetic procurement data, executes all compliance rules, drafts vendor dispute notices, and compiles executive reports into `georgia_pacific_procurement_audit/outputs/`.

## Manual Execution

Run individual stages of the Georgia-Pacific audit pipeline directly:

```bash
cd georgia_pacific_procurement_audit
python gp_data_mock.py
python gp_contract_audit.py
python gp_dispute_generator.py
python gp_report_hub.py
python gp_pdf_summary.py
```

The interactive report hub is written to:

```text
georgia_pacific_procurement_audit/outputs/00_GP_Procurement_Report_Hub.html
```

## Generalized Contract Auditor Package

The repository also includes a modular, domain-agnostic auditor package in `procurement_contract_auditor/` with optional LLM-assisted dispute drafting:

```bash
cd procurement_contract_auditor
cp .env.example .env
python run_audit.py
```

Outputs are written to `procurement_contract_auditor/outputs/`.

## Environment Variables

Optional LLM-enhanced dispute drafting reads configuration from `.env` using `python-dotenv`.

```text
OPENAI_API_KEY=
MODEL_NAME=
```

Do not commit `.env`. Use `.env.example` for non-secret configuration templates.

## Decision & Audit Logic

The audit engine evaluates each invoice line item across:

- Contract rate variance and overcharge calculation.
- Diesel fuel surcharge matrix tier compliance.
- Moisture content threshold and net-weight billing adjustments.
- Authorized vs. unauthorized environmental and freight fee pass-throughs.
- Duplicate invoice pattern detection and contract existence verification.
- Financial leakage aggregation by vendor, facility, and violation category.

The implementation details are documented in `georgia_pacific_procurement_audit/CODE_WALKTHROUGH.md` and `georgia_pacific_procurement_audit/outputs/02_Methodology.md`.

## Report Hub & Deliverables

The generated HTML Report Hub (`00_GP_Procurement_Report_Hub.html`) and output suite include:

- Decision Brief and Run Audit Status.
- Executive Summary of total spend audited and recoverable leakage.
- Line-Item Audit Findings (`CSV` and structured `JSON`).
- Manager Action Plan for prioritized vendor recovery.
- Individual Vendor Dispute Email Drafts organized by invoice and violation type.
- Printable Executive PDF Summary (`Summary.pdf`).

## Key Outputs

| File | Purpose |
| --- | --- |
| `outputs/00_GP_Procurement_Report_Hub.html` | Interactive executive audit dashboard |
| `outputs/Summary.pdf` | Printable executive summary report |
| `outputs/00_Decision_Brief.md` | Concise leadership decision brief |
| `outputs/01_Executive_Summary.md` | High-level audit findings and leakage summary |
| `outputs/02_Audit_Findings.csv` | Detailed line-item contract violations |
| `outputs/GP_Flagged_Violations.json` | Structured JSON payload of flagged anomalies |
| `outputs/05_Manager_Action_Plan.md` | Prioritized vendor recovery and remediation plan |
| `outputs/dispute_emails/` | Individual ready-to-send vendor dispute notices |

## Documentation

| Document | Purpose |
| --- | --- |
| `georgia_pacific_procurement_audit/CODE_WALKTHROUGH.md` | Architecture and module-by-module walkthrough |
| `georgia_pacific_procurement_audit/outputs/02_Methodology.md` | Audit rules, thresholds, and calculation logic |
| `georgia_pacific_procurement_audit/outputs/03_Data_Dictionary.md` | Schema and field definitions |
| `georgia_pacific_procurement_audit/outputs/04_Assumptions_And_Limitations.md` | Synthetic data assumptions and scope boundaries |

## Testing

Run the automated test suite from the repository root:

```bash
python -m pytest -q
```

## What Is Public Versus Synthetic

Public / Reference:

- Georgia-Pacific facility and mill network locations (`gp_public_location_network.csv`)

Synthetic / Simulated:

- Master contract rate schedules and surcharge matrices
- Incoming vendor invoice line items
- Violation injection scenarios (rate overcharges, fuel matrix errors, moisture billing discrepancies, duplicate invoices)

## Limitations

This project should be interpreted as a procurement analytics and automation prototype.

It is not:

- Georgia-Pacific internal ERP, SAP, or accounts payable data.
- A production procurement control tower.
- Legal counsel or binding contract interpretation.
- A substitute for verified internal master service agreements and goods-receipt logs.

## Final Project Status

The current version is ready as a working end-to-end prototype. It is suitable for a portfolio, class presentation, interview discussion, or case-study demonstration when presented transparently as a synthetic-data procurement audit engine with clearly disclosed modeling assumptions.
