# Executive Summary

## Case Context

Georgia-Pacific-style manufacturing networks depend on high-volume raw materials, chemical inputs, recovered fiber, and freight services. Because these purchases are often governed by index formulas, fuel surcharge matrices, and moisture-adjusted billing terms, small invoice errors can become meaningful margin leakage when repeated across a large mill network.

This report evaluates how an automated procurement audit engine can identify contract leakage, quantify recoverable value, and generate supplier-ready dispute documentation.

## Diagnostic Results

- Invoice Rows Audited: 51
- Findings Detected: 10
- Recoverable Leakage Identified: $140,436.75
- Executive Escalation Threshold: $25,000.00
- Suppliers Above Threshold: 2
- Location Network Proxy Size: 75 sites
- Highest Exposure Supplier: Southeast Timber Procurement Co.
- Highest Exposure Commodity: Southern Yellow Pine Pulpwood
- Highest Exposure Issue Type: Contract Rate Violation

## Priority Finding

The largest exposure is invoice `GP-INV-1048` from `Southeast Timber Procurement Co.` for `Southern Yellow Pine Pulpwood`. The engine identified `Moisture Content Billing Violation` with recoverable leakage of $37,620.00.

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
