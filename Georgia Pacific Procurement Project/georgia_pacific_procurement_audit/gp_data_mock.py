"""Generate Georgia-Pacific-style procurement contract and invoice data.

This file acts as the prototype's data orchestration layer. In a real
deployment, these records would come from ERP/AP tables, contract lifecycle
management systems, supplier master data, index feeds, and logistics systems.
For the portfolio prototype, the script creates a defensible mock dataset that
resembles industrial procurement activity across fiber, chemicals, recovered
fiber, and freight.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from random import Random


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"

# Public operating-network proxy used to make invoice destination metadata
# look like a realistic GP footprint without claiming access to internal data.
GP_LOCATIONS = [
    {"location": "Atlanta, Georgia", "site_type": "Corporate World Headquarters", "address": "133 Peachtree St NE"},
    {"location": "Norcross, Georgia", "site_type": "Innovation Institute R&D Center"},
    {"location": "Perdue Hill, Alabama", "site_type": "Alabama River Cellulose Mill"},
    {"location": "Brewton, Alabama", "site_type": "Containerboard Manufacturing Mill"},
    {"location": "Huntsville, Alabama", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Talladega, Alabama", "site_type": "Lumber Production Facility"},
    {"location": "Phoenix, Arizona", "site_type": "Hummingbird Digital Print Facility"},
    {"location": "Yuma, Arizona - Yard 1", "site_type": "Produce Packaging Yard"},
    {"location": "Yuma, Arizona - Yard 2", "site_type": "Produce Packaging Yard"},
    {"location": "Ashdown, Arkansas", "site_type": "Pulp and Paper Mill"},
    {"location": "Crossett, Arkansas", "site_type": "Core Paper & Consumer Products Mill"},
    {"location": "Reedley, California", "site_type": "Agricultural Packaging Produce Yard"},
    {"location": "Salinas, California - Yard 1", "site_type": "Agricultural Packaging Produce Yard"},
    {"location": "Salinas, California - Yard 2", "site_type": "Agricultural Packaging Produce Yard"},
    {"location": "La Mirada, California", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Madera, California", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Modesto, California", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "San Leandro, California", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "City of Industry, California", "site_type": "Corrugated Sheet Feed Stock Sales Office"},
    {"location": "Antioch, California", "site_type": "Gypsum Wallboard Manufacturing Plant"},
    {"location": "Palatka, Florida", "site_type": "Large Kraft Paper & Consumer Products Mill"},
    {"location": "Foley, Florida", "site_type": "Cellulose & Buckeye Pulp Plant Operations"},
    {"location": "Brunswick, Georgia", "site_type": "Cellulose Mill Operations"},
    {"location": "Albany, Georgia", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Augusta, Georgia", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Garden City, Georgia", "site_type": "Logistics & Distribution Hub"},
    {"location": "Madison, Georgia", "site_type": "Plywood & Lumber Manufacturing Plant"},
    {"location": "Marietta, Georgia", "site_type": "Regional Building Products Sales Office"},
    {"location": "Aurora, Illinois", "site_type": "Packaging & Sheet Feeder Plant"},
    {"location": "Lexington, Kentucky", "site_type": "Consumer Products/Dixie Warehousing & Distribution"},
    {"location": "Logansport, Louisiana", "site_type": "Lumber and Wood Products Mill"},
    {"location": "Baileyville, Maine", "site_type": "Hardwood Kraft Pulp Mill"},
    {"location": "Leominster, Massachusetts", "site_type": "Technical & Polypropylene Operations"},
    {"location": "Albion, Michigan", "site_type": "Corrugated Containerboard Sheet Feeder"},
    {"location": "Owosso, Michigan", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Grayling, Michigan", "site_type": "Chemical & Resins Plant"},
    {"location": "New Augusta, Mississippi", "site_type": "Leaf River Cellulose Pulp Mill"},
    {"location": "Monticello, Mississippi", "site_type": "Containerboard & Kraft Linerboard Mill"},
    {"location": "Louisville, Mississippi", "site_type": "Plywood & Engineered Wood Plant"},
    {"location": "Kansas City, Missouri", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Milford, New Jersey", "site_type": "Packaging Sheet Feeder Plant"},
    {"location": "Santa Teresa, New Mexico", "site_type": "Border Regional Sheet Feeder Plant"},
    {"location": "Batavia, New York", "site_type": "Corrugated Board Sheet Feeder"},
    {"location": "Asheboro, North Carolina", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "West Chester, Ohio", "site_type": "Hummingbird Digital Print & Coating Facility"},
    {"location": "Akron, Ohio", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Circleville, Ohio", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Cincinnati, Ohio", "site_type": "Hummingbird Digital Sales Head Office"},
    {"location": "Lebanon, Ohio", "site_type": "Packaging Products Production Site"},
    {"location": "Toledo, Oregon", "site_type": "Containerboard Paper Mill"},
    {"location": "Albany, Oregon", "site_type": "Chemical & Wood Adhesives Resins Plant"},
    {"location": "Bradford, Pennsylvania", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Mt. Wolf, Pennsylvania", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Alcolu, South Carolina", "site_type": "Engineered Lumber & OSB Mill"},
    {"location": "Allendale, South Carolina", "site_type": "Oriented Strand Board (OSB) Plant"},
    {"location": "Clarendon, South Carolina", "site_type": "Oriented Strand Board (OSB) Plant"},
    {"location": "Spartanburg, South Carolina", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Lebanon, Tennessee", "site_type": "Corrugated Board Sheet Feeder Plant"},
    {"location": "Cleveland, Tennessee", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Denton, Texas", "site_type": "Packaging Material Sheet Feeder Plant"},
    {"location": "Waxahachie, Texas", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Diboll, Texas", "site_type": "Major Lumber & Plywood Sawmill Complex"},
    {"location": "Lufkin, Texas", "site_type": "Chemical Plant & Timberlands Operations"},
    {"location": "Big Island, Virginia", "site_type": "Hydro-Integrated Containerboard Paper Mill"},
    {"location": "Martinsville, Virginia", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Brookneal, Virginia", "site_type": "Gladys Oriented Strand Board (OSB) Plant"},
    {"location": "Olympia, Washington", "site_type": "Corrugated Box Packaging Plant"},
    {"location": "Green Bay, Wisconsin", "site_type": "Major Consumer Tissue & Towel Mill"},
    {"location": "Sheboygan, Wisconsin", "site_type": "Corrugated Board Manufacturing Plant"},
    {"location": "Madison, Wisconsin", "site_type": "Packaging Distribution Sales Hub"},
    {"location": "Lovell, Wyoming", "site_type": "Gypsum Wallboard Production Plant"},
    {"location": "Montevideo, Uruguay", "site_type": "International Cellulose Export Sales Office"},
    {"location": "Zug, Switzerland", "site_type": "European Cellulose Export Logistics Office"},
    {"location": "Hong Kong, China", "site_type": "Asian Cellulose Export & Trading Office"},
    {"location": "Englehart, Canada", "site_type": "Ontario Northwoods Oriented Strand Board Plant"},
]

# Supplier origin proxies connect each commodity to a plausible sourcing lane.
# They are used for reporting context, not for real route optimization.
SUPPLIER_ORIGINS = {
    "SYP-PULPWOOD-GT": "Southeast Timber Tract - Waycross, Georgia",
    "CAUSTIC-SODA-DT": "Gulf Coast Chemical Terminal - Mobile, Alabama",
    "SODIUM-CHLORATE-DT": "Southeast Bleaching Chemical Terminal - Brunswick, Georgia",
    "OCC-RECYCLED-TON": "Southeast OCC Recovery Depot - Atlanta, Georgia",
    "FRT-GP-LANE": "Contracted Carrier Lane Origin",
}


def build_master_contract() -> dict[str, object]:
    """Create the mock Master Service Agreement used as audit ground truth.

    The returned dictionary represents the contract state: approved suppliers,
    commodity terms, pricing formulas, surcharge caps, index references,
    diesel fuel surcharge bands, and the financial escalation threshold.
    """

    return {
        "contract_id": "GP-MSA-2026-CHEM-001",
        "buyer": "Georgia-Pacific LLC",
        "supplier_id": "MULTI-SUPPLIER-GP",
        "supplier_name": "Georgia-Pacific Strategic Supplier Pool",
        "effective_start": "2026-01-01",
        "effective_end": "2028-12-31",
        "payment_terms": "Net 45",
        "currency": "USD",
        # Mock market-index baselines simulate paid/industry index structures.
        # These are intentionally proxy values, not live Fastmarkets/Argus data.
        "market_indices": {
            "MOCK_FASTMARKETS_SYP_PULPWOOD_GT": {
                "2026-W27": 34.50,
                "2026-W28": 35.20,
                "2026-W29": 36.10,
                "2026-W30": 35.65,
            },
            "MOCK_ARGUS_CAUSTIC_SODA_DT": {
                "2026-W27": 505.00,
                "2026-W28": 518.00,
                "2026-W29": 532.00,
                "2026-W30": 525.00,
            },
            "MOCK_ARGUS_SODIUM_CHLORATE_DT": {
                "2026-W27": 690.00,
                "2026-W28": 705.00,
                "2026-W29": 718.00,
                "2026-W30": 710.00,
            },
            "MOCK_RISI_OCC_TON": {
                "2026-W27": 95.00,
                "2026-W28": 102.00,
                "2026-W29": 108.00,
                "2026-W30": 104.00,
            },
        },
        # Freight contracts often use diesel-price bands to authorize FSC.
        # The audit engine checks vendor-billed FSC against this matrix.
        "diesel_fsc_matrix": [
            {"min_price": 0.00, "max_price": 3.49, "fsc_percent": 0.10},
            {"min_price": 3.50, "max_price": 3.70, "fsc_percent": 0.12},
            {"min_price": 3.71, "max_price": 4.00, "fsc_percent": 0.15},
            {"min_price": 4.01, "max_price": 99.00, "fsc_percent": 0.18},
        ],
        # The escalation threshold drives whether the dispute layer creates a
        # standard credit memo request or an executive demand.
        "financial_thresholds": {
            "vendor_escalation_threshold": 25000.00,
            "cost_control_note": "Raw materials and energy can represent roughly 50% to 60% of pulp and paper manufacturing costs; small procurement leakage can create material margin exposure at network scale.",
        },
        # Each line item defines the commercial logic for one commodity/service.
        "line_items": [
            {
                "item_code": "SYP-PULPWOOD-GT",
                "description": "Southern Yellow Pine Pulpwood",
                "pricing_type": "moisture_adjusted",
                "dry_weight_rate": 38.00,
                "uom": "green_ton",
                "max_moisture_percent": 50.0,
                "supplier_id": "SUP-TIMBER-210",
                "supplier_name": "Southeast Timber Procurement Co.",
            },
            {
                "item_code": "CAUSTIC-SODA-DT",
                "description": "Sodium Hydroxide (Caustic Soda)",
                "pricing_type": "index_pegged",
                "base_rate": 45.00,
                "index_name": "MOCK_ARGUS_CAUSTIC_SODA_DT",
                "index_multiplier": 1.00,
                "uom": "dry_ton",
                "environmental_surcharge_cap": 4.00,
                "supplier_id": "SUP-CHEM-410",
                "supplier_name": "Southern Industrial Chemicals",
            },
            {
                "item_code": "SODIUM-CHLORATE-DT",
                "description": "Sodium Chlorate",
                "pricing_type": "index_pegged",
                "base_rate": 60.00,
                "index_name": "MOCK_ARGUS_SODIUM_CHLORATE_DT",
                "index_multiplier": 1.00,
                "uom": "dry_ton",
                "environmental_surcharge_cap": 5.50,
                "supplier_id": "SUP-BLEACH-640",
                "supplier_name": "Atlantic Bleaching Chemicals",
            },
            {
                "item_code": "OCC-RECYCLED-TON",
                "description": "Recycled Corrugated Containers (OCC)",
                "pricing_type": "index_pegged",
                "base_rate": 12.00,
                "index_name": "MOCK_RISI_OCC_TON",
                "index_multiplier": 1.00,
                "uom": "ton",
                "environmental_surcharge_cap": 2.00,
                "supplier_id": "SUP-FIBER-330",
                "supplier_name": "Southeast Recovered Fiber Partners",
            },
            {
                "item_code": "FRT-GP-LANE",
                "description": "Contracted Southeast Freight Lane",
                "pricing_type": "diesel_fsc",
                "base_rate": 2.05,
                "uom": "mile",
                "fsc_matrix_name": "DOE On-Highway Diesel FSC Matrix",
                "supplier_id": "SUP-FREIGHT-520",
                "supplier_name": "Southeast Industrial Freight",
            },
        ],
    }


def generate_invoices(count: int = 50, seed: int = 42) -> list[dict[str, object]]:
    """Generate incoming supplier invoices with intentional control failures.

    Most rows are compliant. A small set of invoices is intentionally modified
    to create realistic audit exceptions: index formula overbilling, surcharge
    overages, diesel FSC errors, moisture-adjusted billing leakage, and a
    duplicate invoice pattern.
    """

    rng = Random(seed)
    contract = build_master_contract()
    line_items = contract["line_items"]
    line_item_by_code = {str(item["item_code"]): item for item in line_items}
    invoices: list[dict[str, object]] = []
    # These targeted exceptions make the downstream audit output demonstrable.
    # They simulate the kinds of issues procurement/AP teams would want to catch.
    intentional_errors = {
        7: {"item_code": "SYP-PULPWOOD-GT", "moisture_content_percent": 55.0, "bill_gross_weight": True, "note": "SYP pulpwood billed on gross green tons instead of moisture-adjusted dry tons"},
        13: {"item_code": "CAUSTIC-SODA-DT", "billed_rate_markup": 42.00, "environmental_surcharge": 4.00, "note": "Caustic soda price above index-pegged formula"},
        22: {"item_code": "SODIUM-CHLORATE-DT", "billed_rate_markup": 55.00, "environmental_surcharge": 5.50, "note": "Sodium chlorate price above index-pegged formula"},
        31: {"item_code": "OCC-RECYCLED-TON", "billed_rate_markup": 18.00, "environmental_surcharge": 2.00, "note": "OCC price above recycled fiber index formula"},
        44: {"item_code": "OCC-RECYCLED-TON", "billed_rate_markup": 20.00, "environmental_surcharge": 7.00, "note": "OCC rate and surcharge overcharge"},
        46: {"item_code": "CAUSTIC-SODA-DT", "billed_rate_markup": 65.00, "environmental_surcharge": 4.00, "note": "Caustic soda price materially above formula"},
        47: {"item_code": "FRT-GP-LANE", "billed_fsc_percent": 0.22, "diesel_price": 4.12, "note": "Diesel FSC billed above matrix cap"},
        48: {"item_code": "SYP-PULPWOOD-GT", "moisture_content_percent": 55.0, "bill_gross_weight": True, "note": "SYP pulpwood billed on gross green tons instead of moisture-adjusted dry tons"},
    }

    for index in range(1, count + 1):
        # Rotate through commodities so the invoice batch contains a balanced
        # mix of fiber, chemicals, recovered fiber, and freight activity.
        item = line_items[(index - 1) % len(line_items)]
        quantity = _quantity_for_item(str(item["item_code"]), rng)
        ordered_quantity = float(quantity)
        billed_rate = float(item.get("contract_rate", item.get("base_rate", item.get("dry_weight_rate", 0))))
        surcharge = min(float(item.get("environmental_surcharge_cap", 0.0)), _surcharge_for_item(item, rng))
        index_week = rng.choice(["2026-W27", "2026-W28", "2026-W29", "2026-W30"])
        index_value = ""
        diesel_price = ""
        billed_fsc_percent = ""
        gross_weight_tons = ""
        moisture_content_percent = ""
        billed_dry_tons = ""
        note = "Compliant invoice"

        if item.get("pricing_type") == "index_pegged":
            # Index-pegged invoices bill a formula-derived unit price.
            index_name = str(item["index_name"])
            index_value = float(contract["market_indices"][index_name][index_week])
            billed_rate = round(float(item["base_rate"]) + index_value * float(item["index_multiplier"]), 4)
            surcharge = min(float(item["environmental_surcharge_cap"]), surcharge)
        elif item.get("pricing_type") == "diesel_fsc":
            # Freight invoices bill a base lane rate plus a fuel surcharge.
            diesel_price = rng.choice([3.42, 3.61, 3.86, 4.12])
            billed_rate = float(item["base_rate"])
            billed_fsc_percent = _fsc_percent(float(diesel_price), contract["diesel_fsc_matrix"])
            surcharge = 0.0
        elif item.get("pricing_type") == "moisture_adjusted":
            # Pulpwood is modeled as payable dry tons after moisture discount.
            gross_weight_tons = float(quantity)
            moisture_content_percent = rng.choice([42.0, 48.0, 50.0])
            billed_dry_tons = round(gross_weight_tons * (1 - float(moisture_content_percent) / 100), 2)
            quantity = billed_dry_tons
            billed_rate = float(item["dry_weight_rate"])
            surcharge = 0.0

        if index in intentional_errors:
            # Override selected compliant rows with controlled error scenarios.
            error = intentional_errors[index]
            item = line_item_by_code[str(error["item_code"])]
            quantity = _quantity_for_item(str(item["item_code"]), rng)
            ordered_quantity = float(quantity)
            surcharge = 0.0
            index_value = ""
            diesel_price = ""
            billed_fsc_percent = ""
            gross_weight_tons = ""
            moisture_content_percent = ""
            billed_dry_tons = ""
            if item.get("pricing_type") == "index_pegged":
                index_week = "2026-W29"
                index_name = str(item["index_name"])
                index_value = float(contract["market_indices"][index_name][index_week])
                expected_rate = float(item["base_rate"]) + index_value * float(item["index_multiplier"])
                billed_rate = round(expected_rate + float(error["billed_rate_markup"]), 4)
                surcharge = float(error["environmental_surcharge"])
            elif item.get("pricing_type") == "diesel_fsc":
                diesel_price = float(error["diesel_price"])
                billed_rate = float(item["base_rate"])
                billed_fsc_percent = float(error["billed_fsc_percent"])
                surcharge = 0.0
            elif item.get("pricing_type") == "moisture_adjusted":
                gross_weight_tons = ordered_quantity
                moisture_content_percent = float(error["moisture_content_percent"])
                dry_tons = round(gross_weight_tons * (1 - moisture_content_percent / 100), 2)
                billed_dry_tons = gross_weight_tons if error.get("bill_gross_weight") else dry_tons
                quantity = float(billed_dry_tons)
                billed_rate = float(item["dry_weight_rate"])
                surcharge = 0.0
            else:
                billed_rate = float(error["billed_rate"])
                surcharge = float(error["environmental_surcharge"])
            note = str(error["note"])

        if item.get("pricing_type") == "diesel_fsc":
            invoice_total = round(quantity * billed_rate * (1 + float(billed_fsc_percent)), 2)
        else:
            invoice_total = round(quantity * (billed_rate + surcharge), 2)

        # Destination selection makes each invoice line feel connected to a
        # plausible GP receiving facility for the commodity being purchased.
        destination = _destination_for_item(str(item["item_code"]), rng)
        invoices.append(
            {
                "invoice_id": f"GP-INV-{1000 + index}",
                "invoice_date": f"2026-07-{((index - 1) % 28) + 1:02d}",
                "contract_id": contract["contract_id"],
                "supplier_id": item.get("supplier_id", contract["supplier_id"]),
                "supplier_name": item.get("supplier_name", contract["supplier_name"]),
                "origin_location": SUPPLIER_ORIGINS.get(str(item["item_code"]), "Supplier Origin Not Available"),
                "plant_location": destination["location"],
                "destination_site_type": destination["site_type"],
                "item_code": item["item_code"],
                "item_description": item["description"],
                "pricing_type": item.get("pricing_type", "fixed_rate"),
                "quantity": quantity,
                "uom": item["uom"],
                "billed_rate": billed_rate,
                "environmental_surcharge": surcharge,
                "index_week": index_week,
                "index_value": index_value,
                "diesel_price": diesel_price,
                "billed_fsc_percent": billed_fsc_percent,
                "gross_weight_tons": gross_weight_tons,
                "moisture_content_percent": moisture_content_percent,
                "billed_dry_tons": billed_dry_tons,
                "currency": "USD",
                "invoice_total": invoice_total,
                "mock_data_note": note,
            }
        )

    # Add one duplicate invoice pattern so the audit engine can demonstrate
    # duplicate detection in addition to pricing-rule validation.
    duplicate = invoices[21].copy()
    duplicate["invoice_id"] = "GP-INV-1051"
    duplicate["mock_data_note"] = "Intentional duplicate billing test"
    invoices.append(duplicate)
    return invoices


def _quantity_for_item(item_code: str, rng: Random) -> float:
    """Return commodity-appropriate order quantities for mock invoices.

    The ranges keep quantities directionally realistic: freight is measured in
    miles, chemicals in dry tons, OCC in tons, and pulpwood in green tons.
    """

    if item_code == "SYP-PULPWOOD-GT":
        return float(rng.choice([650, 900, 1250, 1800, 2400]))
    if item_code in {"CAUSTIC-SODA-DT", "SODIUM-CHLORATE-DT"}:
        return float(rng.choice([80, 120, 180, 260, 340, 420]))
    if item_code == "OCC-RECYCLED-TON":
        return float(rng.choice([150, 240, 360, 525, 700, 900]))
    if item_code == "FRT-GP-LANE":
        return float(rng.choice([420, 650, 875, 1100, 1450, 1800]))
    return float(rng.choice([100, 250, 500, 1000]))


def _surcharge_for_item(item: dict[str, object], rng: Random) -> float:
    """Return a realistic small per-unit fee for commodity line items."""

    item_code = str(item["item_code"])
    if item_code == "SYP-PULPWOOD-GT":
        return 0.0
    if item_code == "CAUSTIC-SODA-DT":
        return rng.choice([0.00, 1.25, 2.50, 4.00])
    if item_code == "SODIUM-CHLORATE-DT":
        return rng.choice([0.00, 2.00, 3.25, 5.50])
    if item_code == "OCC-RECYCLED-TON":
        return rng.choice([0.00, 0.75, 1.25, 2.00])
    return 0.0


def _destination_for_item(item_code: str, rng: Random) -> dict[str, str]:
    """Select a plausible GP destination based on the commodity being purchased.

    The filter prevents raw-material invoices from being sent to corporate,
    export, or sales-only locations in the generated data.
    """

    production_sites = [
        site
        for site in GP_LOCATIONS
        if not any(term in site["site_type"] for term in ["Sales", "Export", "Office", "Headquarters", "R&D"])
    ]
    if item_code == "SYP-PULPWOOD-GT":
        candidates = [
            site for site in production_sites if any(term in site["site_type"] for term in ["Pulp", "Lumber", "Plywood", "OSB", "Cellulose"])
        ]
    elif item_code in {"CAUSTIC-SODA-DT", "SODIUM-CHLORATE-DT"}:
        candidates = [
            site for site in production_sites if any(term in site["site_type"] for term in ["Pulp", "Paper", "Cellulose", "Chemical"])
        ]
    elif item_code == "OCC-RECYCLED-TON":
        candidates = [
            site for site in production_sites if any(term in site["site_type"] for term in ["Corrugated", "Containerboard", "Packaging"])
        ]
    else:
        candidates = production_sites
    return rng.choice(candidates)


def write_contract(contract: dict[str, object]) -> None:
    """Write the master contract as JSON and line-item CSV.

    JSON preserves the full nested contract state for the audit engine. CSV is
    included so a business reviewer can inspect the line-item terms directly.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "gp_master_contract.json").write_text(json.dumps(contract, indent=2), encoding="utf-8")

    with (DATA_DIR / "gp_master_contract.csv").open("w", newline="", encoding="utf-8") as handle:
        fieldnames = [
            "contract_id",
            "supplier_id",
            "supplier_name",
            "item_code",
            "description",
            "pricing_type",
            "contract_rate",
            "base_rate",
            "dry_weight_rate",
            "index_name",
            "index_multiplier",
            "uom",
            "environmental_surcharge_cap",
            "max_moisture_percent",
            "fsc_matrix_name",
            "currency",
            "effective_start",
            "effective_end",
            "payment_terms",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for item in contract["line_items"]:
            writer.writerow(
                {
                    "contract_id": contract["contract_id"],
                    "supplier_id": item.get("supplier_id", contract["supplier_id"]),
                    "supplier_name": item.get("supplier_name", contract["supplier_name"]),
                    "item_code": item["item_code"],
                    "description": item["description"],
                    "pricing_type": item.get("pricing_type", "fixed_rate"),
                    "contract_rate": item.get("contract_rate", ""),
                    "base_rate": item.get("base_rate", ""),
                    "dry_weight_rate": item.get("dry_weight_rate", ""),
                    "index_name": item.get("index_name", ""),
                    "index_multiplier": item.get("index_multiplier", ""),
                    "uom": item["uom"],
                    "environmental_surcharge_cap": item.get("environmental_surcharge_cap", ""),
                    "max_moisture_percent": item.get("max_moisture_percent", ""),
                    "fsc_matrix_name": item.get("fsc_matrix_name", ""),
                    "currency": contract["currency"],
                    "effective_start": contract["effective_start"],
                    "effective_end": contract["effective_end"],
                    "payment_terms": contract["payment_terms"],
                }
            )


def _fsc_percent(diesel_price: float, matrix: list[dict[str, float]]) -> float:
    """Return the authorized fuel surcharge percent for a diesel price."""

    for band in matrix:
        if float(band["min_price"]) <= diesel_price <= float(band["max_price"]):
            return float(band["fsc_percent"])
    return float(matrix[-1]["fsc_percent"])


def write_invoices(invoices: list[dict[str, object]]) -> None:
    """Write generated invoice rows to CSV for the audit engine."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with (DATA_DIR / "gp_incoming_invoices.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(invoices[0].keys()))
        writer.writeheader()
        writer.writerows(invoices)


def write_location_network() -> None:
    """Write the public GP operating network proxy used by invoice metadata."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with (DATA_DIR / "gp_public_location_network.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["Location", "Site_Type", "Address"])
        writer.writeheader()
        for site in GP_LOCATIONS:
            writer.writerow(
                {
                    "Location": site["location"],
                    "Site_Type": site["site_type"],
                    "Address": site.get("address", ""),
                }
            )


def main() -> None:
    """Generate the contract, invoice, and location files used by the pipeline."""

    contract = build_master_contract()
    invoices = generate_invoices()
    write_contract(contract)
    write_invoices(invoices)
    write_location_network()
    print(f"Wrote {DATA_DIR / 'gp_master_contract.json'}")
    print(f"Wrote {DATA_DIR / 'gp_master_contract.csv'}")
    print(f"Wrote {DATA_DIR / 'gp_incoming_invoices.csv'}")
    print(f"Wrote {DATA_DIR / 'gp_public_location_network.csv'}")


if __name__ == "__main__":
    main()
