# Run Audit Status

## Latest Validation Summary

- Invoice Rows Audited: 51
- Location Network Rows: 75
- Findings Detected: 10
- Recoverable Leakage Identified: $140,436.75
- Suppliers With Findings: 5
- Suppliers Above Escalation Threshold: 2
- Executive Escalation Threshold: $25,000.00

## Leakage By Issue Type

- Contract Rate Violation: $64,020.00
- Moisture Content Billing Violation: $63,745.00
- Duplicate Invoice Pattern: $6,600.00
- Environmental Surcharge Violation: $6,000.00
- Diesel Fuel Surcharge Matrix Violation: $71.75

## Leakage By Supplier

- Southeast Timber Procurement Co.: $63,745.00
- Southern Industrial Chemicals: $44,940.00
- Southeast Recovered Fiber Partners: $18,480.00
- Atlantic Bleaching Chemicals: $13,200.00
- Southeast Industrial Freight: $71.75

## Output Naming

Use the numbered files for the final review packet. The `GP_*` files remain as raw automation artifacts so it is clear which script produced them.

- `00_GP_Procurement_Report_Hub.html`: Primary consulting report hub
- `00_Decision_Brief.md`: Executive decision request and 30-day action brief
- `00_Run_Audit_Status.md`: Latest run validation summary
- `01_Executive_Summary.md`: Executive narrative and recommendation
- `02_Audit_Findings.csv`: Canonical manager-facing audit evidence
- `03_Dispute_Drafts.md`: Canonical consolidated supplier dispute drafts
- `04_Assumptions_And_Limitations.md`: Proxy data and deployment limitations
- `05_Manager_Action_Plan.md`: Recovery and control roadmap
- `08_GP_Location_Network.csv`: Public operating-network proxy
- `Summary.pdf`: One-page PDF summary
- `GP_Contract_Audit_Findings.csv`: Raw audit engine findings copy
- `GP_Flagged_Violations.json`: Structured automation evidence
- `GP_Dispute_Email_Drafts.md`: Raw dispute generator output copy
- `GP_Dispute_Report.html`: Dispute-specific browser report
