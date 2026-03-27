# Skill: P&ID Analyzer (ISA-5.1-2022)

Analyze Piping and Instrumentation Diagrams (P&IDs) for compliance with ISA-5.1-2022 symbol and tag standards, and verify correct allocation of instruments to DCS vs. SIS layers.

---

## Trigger

User provides a P&ID description, tag list, instrument list, or asks to review / check a P&ID drawing. Keywords: "P&ID review", "tag check", "ISA-5.1", "instrument list", "loop check", "C&E", "cause and effect", "instrument allocation".

---

## Steps

### Step 1 — Identify the Drawing

Collect:
- **Drawing number / title** (e.g., `P&ID-V101-001 Water KO Drum`)
- **Revision** and **date**
- **Scope:** which equipment / process unit is covered
- **Source:** description, text export, or tag list (paste or attach)

### Step 2 — Tag Format Validation (ISA-5.1-2022)

Each instrument tag must follow: `<FUNC>-<LOOP>[-<SUFFIX>]`

| Part | Rule | Example |
|------|------|---------|
| FUNC | 1–5 uppercase letters; first = measured variable, rest = function/modifier | `LAHH`, `FIC`, `PT` |
| LOOP | 3–5 digit loop number | `1001`, `3050` |
| SUFFIX | Optional 1–3 digits (device/channel sequence) | `001`, `02` |

**ISA-5.1 Table 1 — First-letter (measured variable):**

| Letter | Variable |
|--------|----------|
| A | Analysis |
| F | Flow |
| L | Level |
| P | Pressure / Vacuum |
| S | Speed / Frequency |
| T | Temperature |
| Z | Position / Dimension |
| H | Hand (manual) |
| *(others)* | Per ISA-5.1 Table 1 |

**ISA-5.1 Table 1 — Subsequent letters (function):**

| Letter | Function |
|--------|----------|
| A | Alarm |
| C | Control |
| H | High |
| HH | High-High |
| I | Indicate |
| L | Low |
| LL | Low-Low |
| S | Switch |
| T | Transmit |
| V | Valve / Damper |
| Z | Driver / Actuator |
| *(others)* | Per ISA-5.1 Table 1 |

Run `scripts/check-tag-format.py` to batch-validate a tag list.

### Step 3 — Symbol Compliance (ISA-5.1-2022 Table 3 / Figure 1)

Check that instrument bubble symbols match the standard:

| Instrument location | Symbol |
|--------------------|--------|
| Field-mounted, accessible | Circle |
| Board (DCS console) mounted | Circle with horizontal line |
| Behind panel (inaccessible) | Circle with dashed horizontal line |
| DCS software function | Circle with double horizontal line |
| Safety PLC (SIS) function | Circle with diamond inside or hexagon |

Flag any non-standard symbol use or missing instrument bubbles on process lines.

### Step 4 — SIS / BPCS Allocation Check

**Project rule (from CLAUDE.md):**
- **SIS logic** → Triconex TRICON CX only
- **BPCS logic** → Honeywell Experion PKS only
- Mixing is a **CRITICAL** finding

For every interlock and shutdown function identified on the P&ID:

| Check | Expected | Finding |
|-------|----------|---------|
| SIF final elements wired to Triconex output | Yes | ✓/✗ |
| SIF sensors wired to Triconex input | Yes | ✓/✗ |
| DCS regulatory loops on Experion PKS | Yes | ✓/✗ |
| No SIS function noted on DCS bubble | Yes | ✓/✗ |

### Step 5 — Instrument Loop Completeness

For each control loop, verify:
- Sensor / transmitter (e.g., `FT-1001`)
- Controller (e.g., `FIC-1001`) — on DCS for regulatory; on SIS for safety
- Final element (e.g., `FV-1001` control valve or `SDV-1001` shutdown valve)
- Indication to operator (e.g., `FI-1001` on DCS display)
- Alarm tag if required (e.g., `FAH-1001`, `FAL-1001`)

Flag loops where any element is missing or cross-referenced to another drawing without a clear reference note.

### Step 6 — Safety-Related Instrument Identification

Identify all SIF-related tags on the drawing and list:

| SIF Tag | Function | SIL Target | Notes |
|---------|----------|------------|-------|
| `LAHH-XXXX` | High-High Level Shutdown | SIL 2 | Verify on Triconex |
| `PAHH-XXXX` | High-High Pressure Shutdown | SIL 2 | Verify on Triconex |
| *(list all)* | | | |

Cross-check against the SIL assessment register (if available).

### Step 7 — Output Report

```
Drawing        : <number / title>
Revision       : <rev>
Analyzer       : P&ID Analyzer Skill (ISA-5.1)

--- Tag Validation Summary ---
Total tags checked   : N
PASS                 : N
WARN (ISA-5.1 letter): N
FAIL (format error)  : N

--- Symbol Compliance ---
[List non-standard symbols or missing bubbles]

--- SIS / BPCS Allocation ---
[List any mixing violations; confirm correct allocation]

--- Loop Completeness ---
[List incomplete loops with missing elements]

--- SIF Tag Register ---
| SIF Tag | Function | Allocated to | SIL Target | Status |
|---------|----------|-------------|------------|--------|

--- Findings Table ---
| ID | Severity | Tag / Location | Description | ISA-5.1 Clause | Action |
|----|----------|---------------|-------------|----------------|--------|

--- Verdict ---
APPROVED / APPROVED WITH CONDITIONS / REJECTED
```

---

## Constraints & Reminders

- Tag format is **`XX-TTTT-NNN`** per ISA-5.1-2022 and CLAUDE.md engineering rules.
- Use `scripts/check-tag-format.py --file <path>` to automate tag extraction and validation.
- Any SIS function allocated to Experion PKS is an **S1 CRITICAL** finding — escalate immediately.
- This skill performs a **drawing review**. Site walkdown and as-built verification are required before commissioning.
- Severity scale: S1 Critical → S4 Observation (consistent with safety-officer agent).
