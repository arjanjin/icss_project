# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**ICSS/HMI engineering project** for a Water KO Drum (V-101) process control system.

- **Client:** Envision I&C Engineering
- **Scope:** ICSS + HMI implementation for Water KO Drum (V-101)
- **Budget:** 15,000,000 THB | **Duration:** 18 months
- **Safety Target:** SIL 2 (IEC 61511)
- **PM:** Arjin Numsomran (KMITL)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| DCS | Honeywell Experion PKS |
| Safety PLC | Triconex TRICON CX |
| HMI Standard | ANSI/ISA-101.01-2015 |
| P&ID Standard | ISA-5.1-2022 |

## Repository Structure

```
icss_project/
├── agents/     # Remote automation agents
├── docs/       # Engineering documentation
├── scripts/    # Utility and automation scripts
└── skills/     # Custom Claude Code skills
```

## Engineering Rules

- **SIL Calculations:** Must reference IEC 61511-1:2016
- **P&ID Tag Format:** `XX-TTTT-NNN` per ISA-5.1 (e.g., `FT-1001-001`)
- **HMI Background Color:** `#C0C0C0` per ISA-101 standard
- **Safety Logic:** All SIS logic on Triconex TRICON CX; DCS (Experion PKS) handles process control only

## Current Status

- **Phase:** Setup
- **Sprint:** 1
