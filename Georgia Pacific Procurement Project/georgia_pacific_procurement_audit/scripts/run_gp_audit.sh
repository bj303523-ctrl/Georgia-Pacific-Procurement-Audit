#!/usr/bin/env bash
set -euo pipefail

open_report=false
if [[ "${1:-}" == "--open" ]]; then
  open_report=true
elif [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  echo "Usage: georgia_pacific_procurement_audit/scripts/run_gp_audit.sh [--open]"
  echo
  echo "Runs the full Georgia-Pacific procurement audit workflow."
  echo "By default, prints output paths without launching a browser."
  echo "Use --open on macOS to open the report hub after generation."
  exit 0
elif [[ $# -gt 0 ]]; then
  echo "Unknown option: $1" >&2
  echo "Usage: georgia_pacific_procurement_audit/scripts/run_gp_audit.sh [--open]" >&2
  exit 2
fi

# Run the full Georgia-Pacific procurement audit workflow end to end.
# The sequence intentionally mirrors the business process:
# 1. Build contract and invoice data
# 2. Audit invoices against contract rules
# 3. Draft supplier dispute documentation
# 4. Package the findings into the report hub and run status summary
# 5. Generate the one-page summary PDF
cd "$(dirname "$0")/.."
python gp_data_mock.py
python gp_contract_audit.py
python gp_dispute_generator.py
python gp_report_hub.py
python gp_pdf_summary.py

echo
echo "Georgia-Pacific procurement audit complete."
echo "Report hub: outputs/00_GP_Procurement_Report_Hub.html"
echo "Run status: outputs/00_Run_Audit_Status.md"
echo "PDF summary: outputs/Summary.pdf"

if [[ "$open_report" == true ]]; then
  open outputs/00_GP_Procurement_Report_Hub.html
fi
