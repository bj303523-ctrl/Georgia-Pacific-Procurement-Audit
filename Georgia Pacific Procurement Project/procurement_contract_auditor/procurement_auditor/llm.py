"""Dispute email drafting with optional OpenAI API integration."""

from __future__ import annotations

import os
from pathlib import Path

import requests
from dotenv import load_dotenv

from procurement_auditor.audit import AuditFinding


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def draft_dispute_email(finding: AuditFinding) -> str:
    """Draft a supplier dispute email using OpenAI when configured, else fallback."""

    load_dotenv(PROJECT_ROOT / ".env", override=True)
    enabled = os.getenv("ENABLE_LLM_DRAFTING", "false").strip().lower() == "true"
    api_key = os.getenv("OPENAI_API_KEY")
    if enabled and api_key:
        try:
            return _draft_with_openai(finding, api_key, os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))
        except requests.RequestException:
            return _fallback_email(finding, note="LLM request failed; deterministic fallback draft generated.")
    return _fallback_email(finding)


def _draft_with_openai(finding: AuditFinding, api_key: str, model: str) -> str:
    """Request a professional dispute email from the OpenAI Responses API."""

    prompt = f"""
Draft a concise professional supplier dispute email.

Supplier: {finding.supplier_name}
Supplier contact: {finding.supplier_contact}
Invoice: {finding.invoice_id}
PO: {finding.po_number}
Issue: {finding.issue_type}
Item: {finding.item_code} - {finding.item_description}
Billed quantity: {finding.billed_quantity}
Billed rate: {finding.billed_rate}
Contract rate: {finding.contract_rate}
Variance percent: {finding.variance_percent}
Estimated overcharge: {finding.estimated_overcharge}
Recommended action: {finding.recommended_action}

Tone: formal, data-backed, collaborative, and suitable for a procurement manager.
Ask for a credit memo or corrected invoice where appropriate.
"""
    response = requests.post(
        "https://api.openai.com/v1/responses",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "input": prompt,
            "temperature": 0.2,
        },
        timeout=45,
    )
    response.raise_for_status()
    payload = response.json()
    text = payload.get("output_text")
    if text:
        return str(text).strip()
    return _fallback_email(finding, note="LLM response did not include output_text; deterministic fallback draft generated.")


def _fallback_email(finding: AuditFinding, note: str | None = None) -> str:
    """Create a deterministic professional dispute email without an API call."""

    subject = f"Invoice Review: {finding.invoice_id} / {finding.issue_type}"
    note_text = f"\n\nInternal note: {note}" if note else ""
    contract_line = "not available" if finding.contract_rate is None else f"${finding.contract_rate:,.2f}"
    return f"""Subject: {subject}

Dear {finding.supplier_name} Accounts Receivable Team,

During our invoice validation review, we identified a potential contract compliance issue requiring correction before payment approval.

Invoice: {finding.invoice_id}
Purchase Order: {finding.po_number}
Item: {finding.item_code} - {finding.item_description}
Issue Identified: {finding.issue_type}
Billed Rate: ${finding.billed_rate:,.2f}
Contract Rate: {contract_line}
Estimated Overcharge: ${finding.estimated_overcharge:,.2f}

Audit Explanation:
{finding.explanation}

Requested Resolution:
{finding.recommended_action}

Please review the variance and provide either a corrected invoice or a credit memo referencing invoice {finding.invoice_id}. We would appreciate confirmation of the resolution within five business days.

Regards,
Procurement Operations
Contract Compliance Team{note_text}
"""
