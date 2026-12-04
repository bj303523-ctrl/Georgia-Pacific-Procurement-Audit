"""Run the procurement contract audit project end to end."""

from __future__ import annotations

from pathlib import Path

from procurement_auditor.audit import audit_invoices, findings_to_rows, load_csv, write_csv
from procurement_auditor.report import write_outputs


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def main() -> None:
    """Load data, audit invoices, and write all procurement report outputs."""

    invoices = load_csv(DATA_DIR / "vendor_invoices.csv")
    contracts = load_csv(DATA_DIR / "master_contracts.csv")
    findings = audit_invoices(invoices, contracts)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_DIR / "Findings.csv", findings_to_rows(findings))
    write_outputs(OUTPUT_DIR, findings)

    print(f"Audited {len(invoices)} invoice lines against {len(contracts)} contract lines.")
    print(f"Generated {len(findings)} findings.")
    print(f"Wrote {OUTPUT_DIR / 'Procurement_Audit_Report.html'}")


if __name__ == "__main__":
    main()
