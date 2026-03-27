# Skill: HMI Reviewer (ANSI/ISA-101.01-2015)

Review HMI screen designs and configurations for compliance with ANSI/ISA-101.01-2015 as applied to the Water KO Drum (V-101) project.

---

## Trigger

User provides an HMI screen description, screenshot, layout spec, colour scheme, or asks to review / audit an HMI display. Keywords: "HMI review", "display review", "ISA-101", "screen design", "faceplates", "alarm priority", "navigation", "HMI colour".

---

## Steps

Work through each section in order. Collect missing information before proceeding.

### Step 1 — Identify the Display

Collect:
- **Display name / tag** (e.g., `GRP-V101-01 Water KO Drum Overview`)
- **Display type:** Process Overview / Group / Detail / Faceplate / Alarm / Trend / Navigation
- **System:** DCS (Honeywell Experion PKS) or SIS Workstation
- **Operator role** the display targets

### Step 2 — Colour & Contrast Check (ISA-101 §5.5)

| Attribute | ISA-101 Requirement | Check |
|-----------|---------------------|-------|
| Background colour | `#C0C0C0` (medium grey) for process displays | ✓/✗ |
| Equipment (normal state) | Desaturated/grey fill; no bright colours at rest | ✓/✗ |
| Alarm state | Colour change + shape/pattern change (colour not sole indicator) | ✓/✗ |
| Text legibility | Minimum 12 pt for process values; high contrast on grey background | ✓/✗ |
| Colour blind safe | No red/green as sole discriminator | ✓/✗ |

Flag any use of bright green, yellow, or red for normal (non-alarm) states as **NON-COMPLIANT**.

### Step 3 — Alarm Presentation (ISA-101 §5.8 / ISA-18.2)

Verify:
- Alarms are classified: Critical (P1) / High (P2) / Low (P3) / Diagnostic (P4)
- Alarm priority is visually distinct (colour + shape change, not colour alone)
- Suppressed / shelved alarms are clearly indicated
- Alarm acknowledgement state is visible (unacknowledged = flashing)
- No more than 6 unacknowledged alarms per screen recommended (ISA-18.2 guidance)

| Priority | Recommended Colour | Indicator |
|----------|-------------------|-----------|
| P1 Critical | Red (#FF0000) | Flashing + audible |
| P2 High | Orange (#FF8000) | Flashing |
| P3 Low | Yellow (#FFFF00) | Static highlight |
| P4 Diagnostic | Cyan (#00FFFF) | Static |

### Step 4 — Navigation & Hierarchy (ISA-101 §5.3)

Check the display hierarchy:
```
Level 1  →  Plant overview
Level 2  →  Unit / Area overview (V-101 Water KO Drum)
Level 3  →  Group display (vessels, loops)
Level 4  →  Detail / Faceplate (individual instrument)
```

Verify:
- Every display has a clearly labelled **Home** button returning to Level 1
- Navigation breadcrumb or display ID is shown
- Related displays are cross-linked (trend, alarm, detail)
- No more than 3 clicks to reach any Level 4 detail from Level 1

### Step 5 — Process Depiction (ISA-101 §5.6 / ISA-5.1)

For piping and equipment on the display:
- Equipment shapes conform to ISA-5.1-2022 symbology
- Tag labels follow ISA-5.1 format: `XX-TTTT-NNN`
- Process values shown with engineering units and correct decimal places
- Flow direction indicated on process lines
- SIS-controlled elements (on Triconex TRICON CX) are visually distinguished from BPCS elements (Experion PKS) — recommended: SIS border highlight or shield icon

### Step 6 — Faceplate Review (ISA-101 §5.7)

If reviewing a faceplate (individual loop control panel):

| Element | Required |
|---------|----------|
| Tag + description | Yes |
| Process variable (PV) bar + numeric | Yes |
| Setpoint (SP) numeric + adjustable | Yes |
| Output (OP) bar + numeric | Yes |
| Mode indicator (Auto/Manual/Cascade) | Yes |
| Alarm limits visible | Yes |
| Trend button (opens 1-hour trend minimum) | Yes |

### Step 7 — Output Report

Produce a structured findings report:

```
Display        : <name / tag>
Display Type   : <type>
System         : DCS / SIS
Reviewer       : HMI Reviewer Skill (ISA-101)

--- Colour & Contrast ---
Background     : COMPLIANT / NON-COMPLIANT  (<value found>)
Normal state   : COMPLIANT / NON-COMPLIANT
Alarm state    : COMPLIANT / NON-COMPLIANT

--- Alarm Presentation ---
[List findings per priority level]

--- Navigation ---
[List navigation gaps or confirmations]

--- Process Depiction ---
[Tag format issues, symbology gaps]

--- Faceplate (if applicable) ---
[Missing elements]

--- Findings Table ---
| ID | Severity | Location | Description | ISA-101 Clause | Action |
|----|----------|----------|-------------|----------------|--------|

--- Verdict ---
COMPLIANT / COMPLIANT WITH CONDITIONS / NON-COMPLIANT
```

---

## Constraints & Reminders

- The project HMI background standard is **`#C0C0C0`** (ISA-101 medium grey) — any deviation is a finding.
- SIS workstation displays (Triconex) may follow vendor defaults but must still meet ISA-101 alarm colour rules.
- HMI on **Honeywell Experion PKS** only; SIS operator station is separate — never mix control on one display.
- Severity scale mirrors the Safety Officer: S1 Critical → S4 Observation.
- This skill performs a **design review**. FAT screen testing is required before commissioning.
