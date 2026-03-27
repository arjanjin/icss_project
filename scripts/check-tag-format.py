#!/usr/bin/env python3
"""
check-tag-format.py
Validates P&ID instrument tags against ISA-5.1-2022 format.

Tag format:  <FUNC>-<LOOP>[-<SUFFIX>]
  FUNC   : 1–5 uppercase letters (first letter = measured variable,
           subsequent letters = function/modifier per ISA-5.1 Table 1)
  LOOP   : 3–5 digit loop number
  SUFFIX : optional 1–3 digit suffix (e.g., channel or device sequence)

Examples of valid tags:
  FT-1001        PT-2010-001     LAHH-3050-02
  FIC-1001       TT-4001-1       PAHH-1001-001

Usage:
  # Validate tags passed as arguments
  python check-tag-format.py FT-1001 BADTAG PT-2010-001

  # Validate tags read from a file (one tag per line, or embedded in text)
  python check-tag-format.py --file tags.txt

  # Exit code: 0 = all valid, 1 = one or more invalid tags found
"""

import re
import sys
import argparse

# ---------------------------------------------------------------------------
# ISA-5.1-2022 Table 1 — First-letter (measured/initiating variable)
# ---------------------------------------------------------------------------
FIRST_LETTER = {
    "A": "Analysis",
    "B": "Burner/Combustion",
    "C": "User's choice (conductivity, etc.)",
    "D": "User's choice (density, etc.)",
    "E": "Voltage",
    "F": "Flow",
    "G": "User's choice (gauging, etc.)",
    "H": "Hand (manual)",
    "I": "Current (electrical)",
    "J": "Power",
    "K": "Time / Time schedule",
    "L": "Level",
    "M": "User's choice (moisture, etc.)",
    "N": "User's choice",
    "O": "User's choice",
    "P": "Pressure / Vacuum",
    "Q": "Quantity",
    "R": "Radiation",
    "S": "Speed / Frequency",
    "T": "Temperature",
    "U": "Multivariable",
    "V": "Vibration / Mechanical analysis",
    "W": "Weight / Force",
    "X": "Unclassified (cross-reference)",
    "Y": "Event / State / Presence",
    "Z": "Position / Dimension",
}

# ISA-5.1-2022 Table 1 — Subsequent letters (output function / modifier)
SUBSEQUENT_LETTER = {
    "A": "Alarm",
    "C": "Control",
    "D": "Differential",
    "E": "Sensor / Primary element",
    "F": "Ratio / Fraction",
    "G": "Glass / Viewing device",
    "H": "High",
    "I": "Indicate",
    "J": "Scan",
    "K": "Control station",
    "L": "Low",
    "M": "Middle / Intermediate",
    "N": "User's choice",
    "O": "Orifice / Restriction",
    "P": "Point (test connection)",
    "Q": "Integrate / Totalize",
    "R": "Record",
    "S": "Switch",
    "T": "Transmit",
    "U": "Multifunction",
    "V": "Valve / Damper / Louver",
    "W": "Well / Probe",
    "X": "Unclassified (cross-reference)",
    "Y": "Relay / Compute / Convert",
    "Z": "Driver / Actuator / Unclassified final element",
}

# ---------------------------------------------------------------------------
# Regex for the full tag pattern
# ---------------------------------------------------------------------------
TAG_PATTERN = re.compile(
    r"""
    ^
    (?P<func>[A-Z]{1,5})   # Functional identification (1–5 uppercase letters)
    -
    (?P<loop>\d{3,5})      # Loop number (3–5 digits)
    (?:
        -
        (?P<suffix>\d{1,3}) # Optional suffix (1–3 digits)
    )?
    $
    """,
    re.VERBOSE,
)

# Regex to extract candidate tags from free text (e.g., documents)
CANDIDATE_PATTERN = re.compile(r"\b([A-Z]{1,5}-\d{3,5}(?:-\d{1,3})?)\b")


# ---------------------------------------------------------------------------
# Validation logic
# ---------------------------------------------------------------------------

def validate_func(func: str) -> list[str]:
    """Return a list of warning strings for the functional letters."""
    warnings = []
    first = func[0]
    if first not in FIRST_LETTER:
        warnings.append(
            f"First letter '{first}' is not a recognised ISA-5.1 measured variable."
        )
    for ch in func[1:]:
        if ch not in SUBSEQUENT_LETTER:
            warnings.append(
                f"Subsequent letter '{ch}' is not a recognised ISA-5.1 function/modifier."
            )
    return warnings


def validate_tag(tag: str) -> tuple[bool, list[str]]:
    """
    Validate a single tag string.

    Returns:
        (is_valid, messages)  — messages lists errors/warnings; empty = clean.
    """
    tag = tag.strip()
    messages = []

    m = TAG_PATTERN.match(tag)
    if not m:
        messages.append(
            f"Format error — expected <FUNC>-<LOOP>[-<SUFFIX>] "
            f"(e.g., FT-1001, PAHH-1001-001). Got: '{tag}'"
        )
        return False, messages

    func = m.group("func")
    warnings = validate_func(func)
    messages.extend(warnings)

    # Treat unrecognised first-letter as an error; unrecognised subsequent as warning
    is_valid = func[0] in FIRST_LETTER
    return is_valid, messages


# ---------------------------------------------------------------------------
# File scanning
# ---------------------------------------------------------------------------

def scan_file(path: str) -> list[tuple[int, str]]:
    """Return all candidate tags found in a file as (line_number, tag) pairs."""
    found = []
    try:
        with open(path, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, start=1):
                for match in CANDIDATE_PATTERN.finditer(line):
                    found.append((lineno, match.group(1)))
    except FileNotFoundError:
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        sys.exit(2)
    return found


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def report(tag: str, is_valid: bool, messages: list[str], source: str = "") -> None:
    prefix = f"[{source}] " if source else ""
    status = "OK" if (is_valid and not messages) else ("FAIL" if not is_valid else "WARN")
    symbol = {"OK": "✓", "FAIL": "✗", "WARN": "⚠"}.get(status, "?")
    print(f"  {symbol} {prefix}{tag}  [{status}]")
    for msg in messages:
        print(f"      → {msg}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate P&ID instrument tags against ISA-5.1-2022."
    )
    parser.add_argument(
        "tags",
        nargs="*",
        metavar="TAG",
        help="One or more tags to validate (e.g., FT-1001 PAHH-1001-001).",
    )
    parser.add_argument(
        "--file", "-f",
        metavar="PATH",
        help="Scan a file for embedded tags and validate each one found.",
    )
    args = parser.parse_args()

    if not args.tags and not args.file:
        parser.print_help()
        return 0

    any_failure = False

    # --- Validate tags passed as arguments ---
    if args.tags:
        print(f"\nValidating {len(args.tags)} tag(s):")
        for tag in args.tags:
            ok, msgs = validate_tag(tag)
            report(tag, ok, msgs)
            if not ok:
                any_failure = True

    # --- Scan file for embedded tags ---
    if args.file:
        candidates = scan_file(args.file)
        if not candidates:
            print(f"\nNo candidate tags found in: {args.file}")
        else:
            print(f"\nFound {len(candidates)} candidate tag(s) in: {args.file}")
            for lineno, tag in candidates:
                ok, msgs = validate_tag(tag)
                report(tag, ok, msgs, source=f"line {lineno}")
                if not ok:
                    any_failure = True

    # --- Summary ---
    print()
    if any_failure:
        print("RESULT: One or more tags failed ISA-5.1-2022 validation.")
        return 1
    else:
        print("RESULT: All tags passed ISA-5.1-2022 validation.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
