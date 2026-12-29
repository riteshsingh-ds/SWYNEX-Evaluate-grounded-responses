# SWYNEX AI Internship — Task 3: Evaluate Grounded Responses

**Intern:** Ritesh Kumar Singh (`SWX-2026-010836`)  
**Project:** Support Knowledge Assistant (Simulated)  
**Task:** Task 3 — Evaluate grounded responses

## Overview
This repository evaluates a baseline grounded support assistant on the 24 synthetic test cases supplied for SWYNEX Task 3 (`mock-input.json`). Each question is checked against a small, verified knowledge base, including held-out unknown/private-data requests that must safely abstain.

## Files in This Repository
- `mock-input.json` — Original supplied synthetic dataset (24 cases, 5 fields: `case_id`, `intent`, `question`, `reference_answer`, `expected_action`).
- `evaluate_responses.py` — Python script that runs the grounded assistant, scores correctness, and executes validation tests.
- `evaluation_table.csv` — Generated evaluation output for all 24 cases with predicted vs. expected actions, reference vs. predicted answers, and grounding scores.
- `validation.csv` — Recorded validation evidence for 3 required cases (normal, empty input, and constraint violation).
- `README.md` — Project notes, setup, assumptions, and limitations.

## How to Run
No external libraries are required (standard Python 3 only).

```bash
python evaluate_responses.py
