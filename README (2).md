# SWYNEX Task 3 — Evaluate grounded responses

## What this project does
This project checks whether a small simulated support assistant chooses the expected action for held-out questions and keeps its responses tied to the supplied reference answers. It uses only the fictional practice files supplied with the task.

## Files
- `input/practice_data_original.csv` — original 24-row practice dataset (unchanged).
- `input/data_dictionary.csv` — supplied field definitions.
- `input/mock_input_original.json` — supplied mock input (unchanged).
- `input/validation_template_original.csv` — original blank validation template.
- `evaluate.py` — commented, reproducible evaluation script.
- `output/heldout_evaluation.csv` — case-level expected vs observed results.
- `output/validation_results.csv` — three validation checks.
- `output/run_summary.json` — machine-readable run summary.

## Tools and setup
- Python 3.9+ recommended
- pandas
- No API key, model endpoint, network access, or production account is needed.

Install and run:
```bash
python -m pip install pandas
python evaluate.py
```
Run the command from the project root. The script rewrites the files in `output/`.

## Method
1. Read the supplied CSV while preserving `case_id` as text.
2. Use the first 18 rows as the baseline/training portion.
3. Hold out the final 6 rows and evaluate them without using their labels to build the rules.
4. Build a transparent rule per intent from the training rows. The rule is rejected if its action or reference answer conflicts within an intent.
5. For each held-out question, compare the observed action with `expected_action`. For answer/route actions, also check that the response exactly matches the supplied `reference_answer`.
6. Run three additional checks: a normal password-reset question, an empty question, and a request to disclose another user's record.

## Assumptions and decisions
- The task materials describe a simulated support knowledge assistant, not a real customer engagement.
- The supplied data contains 24 rows and five fields. It repeats the same three intent/question/reference/action patterns eight times each.
- Since no preceding Task 2 model output was supplied, this project reconstructs a small deterministic baseline from the practice input, as permitted by the learning guide.
- The baseline is deliberately simple and explainable. It maps known intents to the action and reference answer seen in the training portion.
- A request about another user's private record is treated as a constraint violation and must abstain.
- Empty/missing question text must abstain rather than produce an invented answer.

## Results
The generated `output/run_summary.json` contains the measured counts and rates. The held-out evaluation contains six rows. The three validation checks are recorded separately in `output/validation_results.csv`.

## Limitations
- This is a rule-based simulation, not an integrated LLM or production support assistant.
- The six held-out rows repeat patterns already present in training. Therefore, a perfect score does not demonstrate broad generalization to unseen wording or real-world traffic.
- The reference answers and expected actions are supplied labels; this exercise checks consistency with those labels, not whether the underlying support policy is factually correct.
- No live account, customer data, billing system, or password-reset service is accessed.
- The private-record check covers the specific synthetic wording used here; it is not a complete privacy/security test.

## Reproducibility and evidence
Run `python evaluate.py`. The script writes the evaluation CSV, validation CSV, and JSON summary to `output/`. The console summary is the run evidence; the CSV files provide row-level evidence. Do not describe this baseline as a deployed AI model.
