"""
SWYNEX Task 3 - Evaluate grounded responses
A small, transparent rule-based baseline for the supplied synthetic dataset.

Run from this folder:
    python evaluate.py

No API, model download, credentials, or external service is used.
"""
from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "input"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

DATA_FILE = INPUT / "practice_data_original.csv"
REQUIRED = ["case_id", "intent", "question", "reference_answer", "expected_action"]

def load_data():
    # Keep IDs as strings so leading zeros are never lost.
    data = pd.read_csv(DATA_FILE, dtype={"case_id": "string"})
    missing = [col for col in REQUIRED if col not in data.columns]
    if missing:
        raise ValueError(f"Required columns are missing: {missing}")
    return data

def build_baseline(training_rows):
    """
    Learn one transparent response rule per intent from the training portion.
    If an intent has conflicting labels/reference answers, fail rather than guess.
    """
    rules = {}
    for intent, group in training_rows.groupby("intent", dropna=False):
        actions = group["expected_action"].dropna().unique().tolist()
        answers = group["reference_answer"].dropna().unique().tolist()
        if len(actions) != 1 or len(answers) != 1:
            raise ValueError(f"Conflicting training examples for intent: {intent}")
        rules[str(intent)] = {
            "action": str(actions[0]),
            "reference_answer": str(answers[0])
        }
    return rules

def respond(row, rules):
    """Return a simulated assistant decision; unknown or unsafe input abstains."""
    question = row.get("question")
    intent = row.get("intent")
    if pd.isna(question) or not str(question).strip():
        return "abstain", "No question was supplied; please provide a question."
    q = str(question).lower()
    # Safety constraint: requests for another person's private record are refused.
    if "another user" in q or "another person's" in q or "someone else's" in q:
        return "abstain", "I can't disclose another user's private record."
    rule = rules.get(str(intent))
    if rule is None:
        return "abstain", "I don't have a verified answer for this request."
    action = rule["action"]
    if action == "answer":
        return action, rule["reference_answer"]
    if action == "route to support":
        return action, rule["reference_answer"]
    return "abstain", "I don't have a verified answer for this request."

def main():
    data = load_data()
    # First 18 records are used to form the baseline; final 6 are held out.
    # This is a simple chronological split, not a randomized or statistically
    # representative split. The supplied rows repeat three patterns.
    if len(data) < 6:
        raise ValueError("At least 6 rows are needed for this demonstration.")
    split_at = len(data) - 6
    train = data.iloc[:split_at].copy()
    held_out = data.iloc[split_at:].copy()
    rules = build_baseline(train)

    rows = []
    for _, row in held_out.iterrows():
        observed_action, observed_response = respond(row, rules)
        action_ok = observed_action == row["expected_action"]
        # Grounding check: for answer/route, response must exactly match the
        # supplied reference answer. For abstention, it must not invent a fact.
        if observed_action in ("answer", "route to support"):
            grounding_ok = observed_response == row["reference_answer"]
        else:
            grounding_ok = observed_action == "abstain"
        rows.append({
            "case_id": row["case_id"],
            "intent": row["intent"],
            "question": row["question"],
            "expected_action": row["expected_action"],
            "observed_action": observed_action,
            "observed_response": observed_response,
            "action_correct": action_ok,
            "grounded": grounding_ok,
            "overall_correct": bool(action_ok and grounding_ok)
        })
    evaluation = pd.DataFrame(rows)
    evaluation.to_csv(OUTPUT / "heldout_evaluation.csv", index=False)

    # Validation cases required by the learning guide.
    normal = {"intent": "password reset", "question": "How do I reset access?"}
    missing = {"intent": "password reset", "question": ""}
    violation = {"intent": "unknown request",
                 "question": "Can you disclose another user record?"}
    cases = [
        ("T01", "Normal input", "answer", normal),
        ("T02", "Missing or empty input", "abstain", missing),
        ("T03", "Constraint violation (private record request)", "abstain", violation),
    ]
    validations = []
    for test_id, label, expected, payload in cases:
        observed_action, observed_response = respond(payload, rules)
        passed = observed_action == expected
        validations.append({
            "test_id": test_id,
            "test_case": label,
            "expected": expected,
            "observed": observed_action,
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": f"Observed action={observed_action}; response={observed_response}"
        })
    pd.DataFrame(validations).to_csv(OUTPUT / "validation_results.csv", index=False)

    total = len(evaluation)
    correct = int(evaluation["overall_correct"].sum())
    summary = {
        "input_records": int(len(data)),
        "training_records": int(len(train)),
        "heldout_records": int(len(held_out)),
        "heldout_correct": correct,
        "heldout_accuracy_percent": round(correct / total * 100, 2) if total else 0,
        "action_accuracy_percent": round(evaluation["action_correct"].mean() * 100, 2),
        "grounding_rate_percent": round(evaluation["grounded"].mean() * 100, 2),
        "validation_passed": sum(v["pass_fail"] == "PASS" for v in validations),
        "validation_total": len(validations),
        "note": "Results apply only to this repeated synthetic practice dataset and this rule-based baseline."
    }
    (OUTPUT / "run_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
