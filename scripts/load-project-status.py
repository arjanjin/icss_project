#!/usr/bin/env python3
"""
load-project-status.py
Prints a structured status summary for the ICSS/HMI Water KO Drum (V-101) project.

Reads status from docs/project-status.json if it exists; otherwise displays
the baseline status defined in CLAUDE.md (Phase: Setup, Sprint: 1).

Usage:
  python scripts/load-project-status.py
  python scripts/load-project-status.py --json          # machine-readable output
  python scripts/load-project-status.py --update        # open status file for editing

Exit codes:
  0  Normal
  1  Status file found but contains errors
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

# ---------------------------------------------------------------------------
# Project baseline (mirrors CLAUDE.md)
# ---------------------------------------------------------------------------
BASELINE = {
    "project": "ICSS/HMI Water KO Drum (V-101)",
    "client": "Envision I&C Engineering",
    "pm": "Arjin Numsomran (KMITL)",
    "budget_thb": 15_000_000,
    "duration_months": 18,
    "safety_target": "SIL 2 (IEC 61511)",
    "dcs": "Honeywell Experion PKS",
    "safety_plc": "Triconex TRICON CX",
    "hmi_standard": "ANSI/ISA-101.01-2015",
    "pid_standard": "ISA-5.1-2022",
    "phase": "Setup",
    "sprint": 1,
    "deliverables": [
        {"id": "D-001", "title": "Instrument Index (baseline)",        "status": "NOT STARTED", "owner": "Lead Engineer"},
        {"id": "D-002", "title": "Cause & Effect Matrix (draft)",      "status": "NOT STARTED", "owner": "Safety Officer"},
        {"id": "D-003", "title": "SIL Assessment Register",            "status": "NOT STARTED", "owner": "Safety Officer"},
        {"id": "D-004", "title": "HMI Display Specification",          "status": "NOT STARTED", "owner": "HMI Designer"},
        {"id": "D-005", "title": "P&ID Review Report (V-101)",         "status": "NOT STARTED", "owner": "Lead Engineer"},
        {"id": "D-006", "title": "SIS Logic Narrative (Triconex)",     "status": "NOT STARTED", "owner": "Safety Officer"},
        {"id": "D-007", "title": "BPCS Configuration Spec (Experion)", "status": "NOT STARTED", "owner": "Lead Engineer"},
        {"id": "D-008", "title": "FAT Test Procedure",                 "status": "NOT STARTED", "owner": "Lead Engineer"},
    ],
}

STATUS_FILE = Path(__file__).parent.parent / "docs" / "project-status.json"

STATUS_COLOURS = {
    "NOT STARTED": "\033[90m",   # dark grey
    "IN PROGRESS":  "\033[33m",  # yellow
    "REVIEW":       "\033[36m",  # cyan
    "APPROVED":     "\033[32m",  # green
    "BLOCKED":      "\033[31m",  # red
}
RESET = "\033[0m"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_status() -> dict:
    """Return the project status dict, merging file overrides onto baseline."""
    status = dict(BASELINE)
    status["deliverables"] = [dict(d) for d in BASELINE["deliverables"]]

    if STATUS_FILE.exists():
        try:
            with open(STATUS_FILE, encoding="utf-8") as fh:
                overrides = json.load(fh)
        except json.JSONDecodeError as exc:
            print(f"ERROR: {STATUS_FILE} contains invalid JSON: {exc}", file=sys.stderr)
            sys.exit(1)

        # Merge top-level scalar fields
        for key in ("phase", "sprint"):
            if key in overrides:
                status[key] = overrides[key]

        # Merge deliverable statuses by ID
        override_map = {d["id"]: d for d in overrides.get("deliverables", [])}
        for item in status["deliverables"]:
            if item["id"] in override_map:
                item.update(override_map[item["id"]])

    status["as_of"] = date.today().isoformat()
    return status


def colour(text: str, status_key: str) -> str:
    code = STATUS_COLOURS.get(status_key, "")
    return f"{code}{text}{RESET}" if code else text


def print_summary(status: dict) -> None:
    print()
    print("=" * 62)
    print(f"  {status['project']}")
    print("=" * 62)
    print(f"  Client        : {status['client']}")
    print(f"  PM            : {status['pm']}")
    print(f"  Budget        : {status['budget_thb']:,} THB")
    print(f"  Duration      : {status['duration_months']} months")
    print(f"  Safety Target : {status['safety_target']}")
    print(f"  DCS           : {status['dcs']}")
    print(f"  Safety PLC    : {status['safety_plc']}")
    print(f"  HMI Standard  : {status['hmi_standard']}")
    print(f"  P&ID Standard : {status['pid_standard']}")
    print()
    print(f"  Phase  : {status['phase']}    Sprint : {status['sprint']}")
    print(f"  As of  : {status['as_of']}")
    print()
    print("  Deliverables")
    print("  " + "-" * 58)
    fmt = "  {id:<8} {title:<40} {status}"
    for item in status["deliverables"]:
        owner_note = f"  [{item.get('owner', '')}]" if item.get("owner") else ""
        coloured_status = colour(item["status"], item["status"])
        print(f"  {item['id']:<8} {item['title']:<40} {coloured_status}{owner_note}")
    print()

    # Highlight blockers
    blocked = [d for d in status["deliverables"] if d["status"] == "BLOCKED"]
    if blocked:
        print("  BLOCKERS:")
        for b in blocked:
            print(f"    {b['id']} — {b['title']}: {b.get('blocker_note', 'See status file')}")
        print()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Display ICSS project status for Water KO Drum (V-101)."
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Output status as JSON (machine-readable)."
    )
    parser.add_argument(
        "--update", action="store_true",
        help=f"Open or create {STATUS_FILE} for editing."
    )
    args = parser.parse_args()

    if args.update:
        STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
        if not STATUS_FILE.exists():
            # Write a minimal template
            template = {
                "phase": BASELINE["phase"],
                "sprint": BASELINE["sprint"],
                "deliverables": [
                    {"id": d["id"], "status": d["status"]}
                    for d in BASELINE["deliverables"]
                ],
            }
            with open(STATUS_FILE, "w", encoding="utf-8") as fh:
                json.dump(template, fh, indent=2)
            print(f"Created status file: {STATUS_FILE}")

        editor = os.environ.get("EDITOR", "notepad" if sys.platform == "win32" else "nano")
        subprocess.run([editor, str(STATUS_FILE)])
        return 0

    status = load_status()

    if args.json:
        print(json.dumps(status, indent=2))
    else:
        print_summary(status)

    return 0


if __name__ == "__main__":
    sys.exit(main())
