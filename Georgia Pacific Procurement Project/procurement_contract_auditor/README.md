# AI-Driven Procurement & Dispute Automation Engine

## Overview

This project audits vendor invoices against master contract terms to identify contract leakage, duplicate billings, unauthorized freight charges, and pricing variances. It then drafts professional supplier dispute emails for any flagged overcharges.

The project is designed as a procurement, sourcing, and cost-management automation prototype.

## Business Purpose

Procurement teams often lose margin through invoice leakage: vendors bill above contracted rates, duplicate purchase-order lines, add unauthorized freight, or submit charges outside contract terms. This engine automates the first-pass audit and creates dispute-ready documentation.

## What It Does

1. Reads vendor invoices from `data/vendor_invoices.csv`.
2. Reads contracted rates and terms from `data/master_contracts.csv`.
3. Cross-references each invoice line against the contract.
4. Flags:
   - Contract rate overcharges
   - Duplicate invoice lines
   - Unauthorized freight charges
   - Missing contracts
   - Currency mismatches
5. Calculates estimated overcharge exposure.
6. Generates dispute email drafts for flagged suppliers.
7. Writes a browser-based report hub and CSV outputs.

## Run It

From the main workspace:

```bash
python procurement_contract_auditor/run_audit.py
```

Or:

```bash
procurement_contract_auditor/scripts/run_audit.sh
```

The main report is generated here:

```text
procurement_contract_auditor/outputs/Procurement_Audit_Report.html
```

## Optional LLM Integration

The engine works without an API key by using deterministic professional email templates.

If you want live LLM-generated dispute drafts, create a `.env` file in this project folder:

```text
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
ENABLE_LLM_DRAFTING=true
```

If no key is configured, the fallback drafting engine still produces polished dispute emails.

## Outputs

| Output | Purpose |
| --- | --- |
| `outputs/Procurement_Audit_Report.html` | Browser-based report hub |
| `outputs/Findings.csv` | Detailed audit findings |
| `outputs/Dispute_Email_Drafts.md` | All supplier dispute drafts |
| `outputs/Executive_Summary.md` | Business summary |
| `outputs/dispute_emails/` | One markdown email draft per disputed invoice |

## Resume Bullet

Built an AI-driven procurement and contract-audit engine that parses vendor invoices, validates billed rates against master service agreements, flags duplicate billings and unauthorized freight charges, and drafts supplier dispute emails using optional LLM workflows.
