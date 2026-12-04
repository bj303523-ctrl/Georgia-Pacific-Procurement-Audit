"""Create a one-page PDF summary without external dependencies.

The PDF is an optional presentation artifact for quick review. It summarizes
the same findings as the report hub in a compact format that can be opened,
shared, or referenced in an interview without launching the full HTML report.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"
GP_GREEN = (0.090, 0.255, 0.184)
WHITE = (1.000, 1.000, 1.000)
BLACK = (0.122, 0.161, 0.200)


def load_findings() -> list[dict[str, str]]:
    """Load the finalized audit findings used by the report hub."""

    with (OUTPUT_DIR / "02_Audit_Findings.csv").open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def money(value: float | str) -> str:
    """Format a numeric value as dollars."""

    return f"${float(value):,.2f}"


def aggregate(rows: list[dict[str, str]], field: str) -> dict[str, float]:
    """Aggregate variance amount by a selected findings field."""

    totals: dict[str, float] = defaultdict(float)
    for row in rows:
        totals[row[field]] += float(row["Variance Amount"])
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))


def wrap(text: str, limit: int = 92) -> list[str]:
    """Wrap text into PDF-friendly line lengths."""

    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    length = 0
    for word in words:
        add = len(word) + (1 if current else 0)
        if current and length + add > limit:
            lines.append(" ".join(current))
            current = [word]
            length = len(word)
        else:
            current.append(word)
            length += add
    if current:
        lines.append(" ".join(current))
    return lines


def escape_pdf(text: str) -> str:
    """Escape text for a PDF string literal."""

    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def add_text_line(
    commands: list[str],
    x: int,
    y: int,
    text: str,
    font: str = "F1",
    size: int = 9,
    color: tuple[float, float, float] = BLACK,
) -> None:
    """Append one text drawing command to the PDF content stream."""

    red, green, blue = color
    commands.append(f"{red:.3f} {green:.3f} {blue:.3f} rg BT /{font} {size} Tf {x} {y} Td ({escape_pdf(text)}) Tj ET")


def add_filled_rect(commands: list[str], x: int, y: int, width: int, height: int, color: tuple[float, float, float]) -> None:
    """Append one filled rectangle drawing command."""

    red, green, blue = color
    commands.append(f"{red:.3f} {green:.3f} {blue:.3f} rg {x} {y} {width} {height} re f")


def add_section_heading(commands: list[str], x: int, y: int, heading: str) -> None:
    """Add a heading with the same green accent used in the report hub."""

    add_text_line(commands, x, y, heading, "F2", 12)
    add_filled_rect(commands, x, y - 5, 128, 1, GP_GREEN)


def build_pdf_content() -> str:
    """Build the one-page PDF content stream.

    The content is intentionally concise: headline metrics, diagnostic findings,
    recommended actions, roadmap, and assumption note.
    """

    findings = load_findings()
    total_leakage = sum(float(row["Variance Amount"]) for row in findings)
    supplier_totals = aggregate(findings, "Supplier Name")
    commodity_totals = aggregate(findings, "Item Description")
    issue_totals = aggregate(findings, "Issue Type")
    top_supplier, top_supplier_value = next(iter(supplier_totals.items()))
    top_commodity, top_commodity_value = next(iter(commodity_totals.items()))
    top_issue, top_issue_value = next(iter(issue_totals.items()))
    largest = max(findings, key=lambda row: float(row["Variance Amount"]))

    metrics = [
        f"Invoice Rows Audited: 51",
        f"Findings Detected: {len(findings)}",
        f"Recoverable Leakage: {money(total_leakage)}",
        "Executive Threshold: $25,000.00",
    ]

    commands: list[str] = []
    add_filled_rect(commands, 0, 676, 612, 116, GP_GREEN)
    y = 748
    add_text_line(commands, 42, y, "Georgia-Pacific Procurement Report", "F2", 20, WHITE)
    y -= 24
    add_text_line(commands, 42, y, "Consulting-style prototype for contract compliance, supplier leakage recovery, and dispute automation.", "F1", 10, WHITE)
    y -= 30
    add_text_line(commands, 42, y, " | ".join(metrics), "F2", 10, WHITE)
    y = 640

    # Sections mirror the consulting-style flow used by the HTML report hub.
    sections = [
        (
            "Case Context",
            [
                "GP-style mill operations rely on high-volume fiber, chemical, recovered fiber, and freight procurement. These categories often use index formulas, diesel surcharge matrices, and moisture-adjusted billing terms.",
                "The case asks how procurement can identify overbilling quickly, quantify recoverable value, and generate supplier-ready dispute documentation.",
            ],
        ),
        (
            "Diagnostic Findings",
            [
                f"Top supplier exposure: {top_supplier} at {money(top_supplier_value)}.",
                f"Top commodity exposure: {top_commodity} at {money(top_commodity_value)}.",
                f"Top issue type: {top_issue} at {money(top_issue_value)}.",
                f"Largest single finding: {largest['Invoice ID']} - {largest['Issue Type']} for {money(largest['Variance Amount'])}.",
            ],
        ),
        (
            "Recommended Actions",
            [
                "Recover confirmed leakage from suppliers above the 30-day escalation threshold.",
                "Convert index, diesel FSC, moisture, and duplicate checks into pre-payment controls.",
                "Require index week, diesel price band, and moisture documentation on supplier invoices.",
                "Use generative drafting only after deterministic audit math proves the exception.",
            ],
        ),
        (
            "30-60-90 Day Roadmap",
            [
                "First 30 days: validate formulas, map invoice fields, run recent-history audit, and recover confirmed leakage.",
                "Days 31-60: add pre-payment exception workflows and supplier leakage scorecards.",
                "Days 61-90: integrate with ERP/AP workflows and track recovered value as a procurement KPI.",
            ],
        ),
    ]

    for heading, lines in sections:
        add_section_heading(commands, 42, y, heading)
        y -= 18
        for line in lines:
            for wrapped in wrap(line):
                add_text_line(commands, 54, y, f"- {wrapped}", "F1", 9)
                y -= 14
        y -= 14

    note = (
        "Note: This portfolio prototype uses mock invoices, proxy locations, and simulated market-index baselines. "
        "It does not represent GP internal contracts, actual suppliers, actual prices, or confidential operational data."
    )
    add_section_heading(commands, 42, y, "Important Assumption")
    y -= 16
    for line in wrap(note, 98):
        add_text_line(commands, 54, y, line, "F1", 8)
        y -= 12
    return "\n".join(commands)


def write_pdf(path: Path, content: str) -> None:
    """Write a minimal valid PDF file with Helvetica text.

    The project uses a small built-in PDF writer to avoid requiring reportlab or
    other dependencies on the user's machine.
    """

    stream = content.encode("latin-1", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    path.write_bytes(pdf)


def main() -> None:
    """Generate the PDF summary and print its path."""

    output_path = OUTPUT_DIR / "Summary.pdf"
    write_pdf(output_path, build_pdf_content())
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
