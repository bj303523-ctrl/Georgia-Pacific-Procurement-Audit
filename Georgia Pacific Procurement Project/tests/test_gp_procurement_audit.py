"""Regression tests for the Georgia-Pacific procurement audit workflow."""

from __future__ import annotations

import csv
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GP_ROOT = PROJECT_ROOT / "georgia_pacific_procurement_audit"
sys.path.insert(0, str(GP_ROOT))

import gp_contract_audit  # noqa: E402
import gp_data_mock  # noqa: E402
import gp_dispute_generator  # noqa: E402
import gp_pdf_summary  # noqa: E402
import gp_report_hub  # noqa: E402


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _write_inputs_and_findings() -> list[dict[str, object]]:
    gp_data_mock.main()
    violations = gp_contract_audit.audit_invoices()
    gp_contract_audit.write_violations(violations)
    return violations


def test_gp_mock_data_generation_has_expected_scope() -> None:
    """Verify the mock data has enough operating context for the case study."""

    contract = gp_data_mock.build_master_contract()
    invoices = gp_data_mock.generate_invoices()

    assert len(contract["line_items"]) == 5
    assert len(gp_data_mock.GP_LOCATIONS) == 75
    assert len(invoices) == 51
    assert {row["pricing_type"] for row in invoices} >= {"index_pegged", "diesel_fsc", "moisture_adjusted"}
    assert any("duplicate" in str(row["mock_data_note"]).lower() for row in invoices)


def test_gp_contract_audit_detects_expected_controls() -> None:
    """Verify the deterministic audit engine catches the seeded violations."""

    violations = _write_inputs_and_findings()
    total_leakage = sum(float(row["Variance Amount"]) for row in violations)
    issue_types = {str(row["Issue Type"]) for row in violations}

    assert len(violations) == 10
    assert round(total_leakage, 2) == 140436.75
    assert issue_types == {
        "Contract Rate Violation",
        "Diesel Fuel Surcharge Matrix Violation",
        "Duplicate Invoice Pattern",
        "Environmental Surcharge Violation",
        "Moisture Content Billing Violation",
    }
    assert all(float(row["Variance Amount"]) > 0 for row in violations)
    assert all(str(row["Recommended Action"]) for row in violations)


def test_gp_dispute_generation_adds_escalation_metadata(monkeypatch) -> None:
    """Verify supplier-ready disputes are generated without requiring an LLM."""

    violations = _write_inputs_and_findings()
    monkeypatch.setenv("ENABLE_LLM_DRAFTING", "false")

    gp_dispute_generator.write_disputes(violations)

    dispute_files = sorted((GP_ROOT / "outputs" / "dispute_emails").glob("*.md"))
    consolidated = (GP_ROOT / "outputs" / "GP_Dispute_Email_Drafts.md").read_text(encoding="utf-8")

    assert len(dispute_files) == len(violations)
    assert "Executive Demand for Credit Memo" in consolidated
    assert "Credit Memo Request" in consolidated
    assert all("Escalation Level" in draft.read_text(encoding="utf-8") for draft in dispute_files)


def test_gp_report_packet_writes_status_and_canonical_outputs(monkeypatch) -> None:
    """Verify the report hub writes canonical packet files and status metrics."""

    violations = _write_inputs_and_findings()
    monkeypatch.setenv("ENABLE_LLM_DRAFTING", "false")
    gp_dispute_generator.write_disputes(violations)

    gp_report_hub.main()
    gp_pdf_summary.main()

    output_dir = GP_ROOT / "outputs"
    status = (output_dir / "00_Run_Audit_Status.md").read_text(encoding="utf-8")
    hub = (output_dir / "00_GP_Procurement_Report_Hub.html").read_text(encoding="utf-8")
    decision_brief = (output_dir / "00_Decision_Brief.md").read_text(encoding="utf-8")
    executive_summary = (output_dir / "01_Executive_Summary.md").read_text(encoding="utf-8")
    methodology = (output_dir / "02_Methodology.md").read_text(encoding="utf-8")
    findings = _read_csv(output_dir / "02_Audit_Findings.csv")

    assert (output_dir / "00_GP_Procurement_Report_Hub.html").exists()
    assert (output_dir / "00_Decision_Brief.md").exists()
    assert (output_dir / "01_Executive_Summary.md").exists()
    assert (output_dir / "02_Audit_Findings.csv").exists()
    assert (output_dir / "03_Dispute_Drafts.md").exists()
    assert (output_dir / "Summary.pdf").exists()
    assert len(findings) == 10
    assert "Recoverable Leakage Identified: $140,436.75" in status
    assert "00_Decision_Brief.md" in status
    assert "Use the numbered files for the final review packet" in status
    assert "Decision Needed" in decision_brief
    assert "30-Day Success Measure" in decision_brief
    assert "00_Decision_Brief.md" in hub
    assert "00_Run_Audit_Status.md" in hub
    assert "Procurement Control Tower Design" in hub
    assert "AI Drafting Mode" in hub
    assert "AI does not calculate expected cost" in hub
    assert "Control Tower Design" in executive_summary
    assert "AI Drafting Guardrails" in methodology
