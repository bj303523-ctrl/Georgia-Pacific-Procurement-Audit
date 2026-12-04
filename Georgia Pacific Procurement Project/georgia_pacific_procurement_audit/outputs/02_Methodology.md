# Methodology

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
