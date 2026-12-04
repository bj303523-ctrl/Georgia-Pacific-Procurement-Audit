#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
python run_audit.py
open outputs/Procurement_Audit_Report.html
