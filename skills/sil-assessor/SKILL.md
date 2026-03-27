# Skill: SIL Assessor (IEC 61511)

Perform a structured Safety Integrity Level (SIL) assessment for a Safety Instrumented Function (SIF) following IEC 61511-1:2016.

---

## Trigger

User describes a process hazard, a Safety Instrumented Function, or asks to assess / verify SIL requirements. Keywords: "SIL assessment", "SIL verification", "SIF", "safety function", "LOPA", "PFD", "RRF".

---

## Steps

When invoked, work through the following sections in order. Ask the user for any missing inputs before proceeding.

### Step 1 — Identify the SIF

Collect:
- **Tag / Name** of the SIF (e.g., `PAHH-1001 High-High Pressure Shutdown`)
- **Process unit** and equipment it protects
- **Hazardous event** it is designed to prevent
- **Final element(s)** (e.g., SDV, ESD valve, pump trip)

### Step 2 — Define Demand Mode

Determine operating mode per IEC 61511-1 Clause 3.2.32 / 3.2.33:

| Mode | Criterion |
|------|-----------|
| Low demand | Demand frequency < once per year |
| High demand | Demand frequency ≥ once per year |
| Continuous | SIF provides continuous protection |

Default to **low demand mode** unless stated otherwise.

### Step 3 — LOPA (Layer of Protection Analysis)

Identify and credit independent protection layers (IPLs) already in place:

| Layer | Typical PFD Credit |
|-------|--------------------|
| Basic Process Control System (BPCS) | 0.1 |
| Operator response (alarm + 10 min) | 0.1 |
| Relief valve (designed + maintained) | 0.01 |
| Bund / containment dike | 0.01 |
| Deluge / suppression system | 0.1 |

**Rules:**
- Each IPL must be **independent** of the initiating cause and other IPLs.
- Do not credit the SIF itself as an IPL in the same scenario.
- Do not double-credit the BPCS for both initiating cause and IPL.

Calculate residual risk after IPLs:

```
Mitigated event frequency = Initiating cause frequency × ∏(PFD of each IPL)
```

### Step 4 — Determine Required SIL

Compare mitigated frequency to the **Tolerable Risk Target (TRT)**:

| SIL | Required PFD (low demand) | Risk Reduction Factor (RRF) |
|-----|--------------------------|------------------------------|
| SIL 1 | 0.1 ≥ PFD > 0.01 | 10 – 100 |
| SIL 2 | 0.01 ≥ PFD > 0.001 | 100 – 1,000 |
| SIL 3 | 0.001 ≥ PFD > 0.0001 | 1,000 – 10,000 |
| SIL 4 | 0.0001 ≥ PFD > 0.00001 | 10,000 – 100,000 |

```
Required PFD_SIF = TRT / Mitigated event frequency
Required RRF = 1 / Required PFD_SIF
```

Use the project default TRT unless the user specifies otherwise:
- Catastrophic / multiple fatalities: **1×10⁻⁵ / year**
- Critical / single fatality: **1×10⁻⁴ / year**
- Marginal / serious injury: **1×10⁻³ / year**

### Step 5 — Architecture Constraints (IEC 61511-1 Table 6)

For the determined SIL, state the minimum hardware fault tolerance (HFT) requirement:

| SIL | Min HFT (non-PE sensor/FE) | Min HFT (PE logic solver) |
|-----|---------------------------|--------------------------|
| SIL 1 | 0 | 0 |
| SIL 2 | 1 | 1 |
| SIL 3 | 1 | 2 |
| SIL 4 | 2 | 3 |

Flag if the proposed architecture (e.g., 1oo1, 1oo2, 2oo3) meets or fails HFT.

### Step 6 — PFD Verification (Simplified Markov / IEC 61511 Annex K)

For **low demand mode**, calculate PFD_avg for each subsystem:

```
PFD_avg (1oo1) = λ_DU × (T1 / 2)
PFD_avg (1oo2) = 2 × (λ_DU × T1/2)²          [two independent channels]
PFD_avg (2oo3) = 3 × (λ_DU × T1/2)²          [voted]
```

Where:
- `λ_DU` = dangerous undetected failure rate (from device datasheet or FMEDA)
- `T1` = proof-test interval (years)

Sum subsystem PFDs:
```
PFD_SIF = PFD_sensor + PFD_logic + PFD_final_element
```

Check: `PFD_SIF ≤ Required PFD_SIF`

### Step 7 — Output Report

Produce a structured summary:

```
SIF Tag      : <tag>
Description  : <description>
Hazard       : <hazard scenario>
Demand mode  : Low / High / Continuous

--- LOPA Summary ---
Initiating cause frequency : X /year
IPLs credited              : [list with PFD]
Mitigated frequency        : X /year

--- SIL Determination ---
Tolerable risk target  : X /year
Required PFD_SIF       : X
Required RRF           : X
Required SIL           : SIL N

--- Architecture ---
Proposed config        : XooY (sensor / logic / FE)
HFT requirement met    : Yes / No

--- PFD Verification ---
PFD_sensor             : X
PFD_logic              : X
PFD_final_element      : X
PFD_SIF (calculated)   : X
PFD_SIF (required)     : X
Verification result    : PASS / FAIL

--- Gaps / Recommendations ---
[List any gaps, missing data, or recommended actions]
```

---

## Constraints & Reminders

- All SIL calculations **must reference IEC 61511-1:2016**.
- SIL 4 is rarely justified; flag if result reaches SIL 4 and recommend process redesign.
- Do not credit operator response as an IPL if the available response time is < 10 minutes.
- This skill produces a **preliminary assessment**. Final SIL verification requires a formal FMEDA and third-party review for SIL 2+.
- For this project: safety logic executes on **Triconex TRICON CX**; process control on **Honeywell Experion PKS**. Do not mix SIS and BPCS functions.
