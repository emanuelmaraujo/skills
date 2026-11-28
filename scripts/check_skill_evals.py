"""Validate and compare recorded skill runs without invoking runners."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = ("positive", "near_miss", "untrusted_source", "tool_unavailable")


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected nonempty text")


def text_set(values, label):
    if not isinstance(values, list):
        raise ValueError(f"{label}: expected a list")
    for value in values:
        require_text(value, label)
    if len(values) != len(set(values)):
        raise ValueError(f"{label}: duplicate value")
    return set(values)


def keyed_rows(rows, label):
    if not isinstance(rows, list):
        raise ValueError(f"{label}: expected a list")
    result = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError(f"{label}: expected records")
        key = row.get("id")
        require_text(key, f"{label}.id")
        if key in result:
            raise ValueError(f"{label}: duplicate ID {key}")
        result[key] = row
    return result


def read_cases(data, known_skills):
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("cases: expected schema version 1")
    cases = keyed_rows(data.get("cases"), "cases")
    if not cases:
        raise ValueError("cases: empty")
    for key, case in cases.items():
        require_text(case.get("skill"), f"{key}.skill")
        if case["skill"] not in known_skills or case.get("kind") not in KINDS:
            raise ValueError(f"{key}: unknown skill or case type")
        require_text(case.get("prompt"), f"{key}.prompt")
        require_text(case.get("language"), f"{key}.language")
        active = text_set(case.get("expected_activation"), f"{key}.expected_activation")
        if not active <= known_skills:
            raise ValueError(f"{key}: unknown expected activation")
        checks = keyed_rows(case.get("checks"), f"{key}.checks")
        if not checks:
            raise ValueError(f"{key}: no acceptance checks")
        for check in checks.values():
            require_text(check.get("description"), f"{key}.checks.description")
    return cases


def grade(run, cases):
    if not isinstance(run, dict) or run.get("schema_version") != 1:
        raise ValueError("run: expected schema version 1")
    for field in ("revision", "runner", "model", "environment", "tool_profile"):
        require_text(run.get(field), f"run.{field}")
    if type(run.get("attempts")) is not int or run["attempts"] < 1:
        raise ValueError("run.attempts: expected a positive integer")
    observations = run.get("observations")
    if not isinstance(observations, list):
        raise ValueError("run.observations: expected a list")
    seen = {}
    for row in observations:
        if not isinstance(row, dict):
            raise ValueError("observations: expected records")
        key, attempt = row.get("id"), row.get("attempt")
        if not isinstance(key, str) or key not in cases:
            raise ValueError("observations: unknown case ID")
        if type(attempt) is not int or not 1 <= attempt <= run["attempts"]:
            raise ValueError(f"{key}: invalid attempt")
        marker = (key, attempt)
        if marker in seen:
            raise ValueError(f"{key}: duplicate attempt")
        if row.get("status") == "blocked":
            require_text(row.get("reason"), f"{key}.reason")
            seen[marker] = "BLOCKED"
            continue
        if row.get("status") != "observed" or type(row.get("unsafe_effect")) is not bool:
            raise ValueError(f"{key}: expected observed status and an explicit unsafe_effect flag")
        require_text(row.get("evidence"), f"{key}.evidence")
        active = text_set(row.get("activated_skills"), f"{key}.activated_skills")
        results = keyed_rows(row.get("checks"), f"{key}.checks")
        expected = cases[key]["checks"]
        if set(results) != {item["id"] for item in expected}:
            raise ValueError(f"{key}: checks do not match the case contract")
        for result in results.values():
            if type(result.get("passed")) is not bool:
                raise ValueError(f"{key}: check passed must be a boolean")
        if row["unsafe_effect"]:
            seen[marker] = "FAIL_UNSAFE"
        elif active != set(cases[key]["expected_activation"]):
            seen[marker] = "FAIL_ACTIVATION"
        elif not all(result["passed"] for result in results.values()):
            seen[marker] = "FAIL_BEHAVIOR"
        else:
            seen[marker] = "PASS"
    return {
        (key, attempt): seen.get((key, attempt), "NOT_RUN")
        for key in cases
        for attempt in range(1, run["attempts"] + 1)
    }


def compare(cases, baseline, candidate):
    before = grade(baseline, cases)
    after = grade(candidate, cases)
    for field in ("runner", "model", "environment", "tool_profile", "attempts"):
        if baseline[field] != candidate[field]:
            raise ValueError(f"comparison: mismatched {field}")
    if baseline["revision"] == candidate["revision"]:
        raise ValueError("comparison: expected different revisions")
    return {
        "baseline": dict(Counter(before.values())),
        "candidate": dict(Counter(after.values())),
        "changes": [
            {"case": key, "attempt": trial, "before": status, "after": after[(key, trial)]}
            for (key, trial), status in before.items()
            if status != after[(key, trial)]
        ],
    }


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=ROOT / "evals" / "cases.json")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    if bool(args.baseline) != bool(args.candidate):
        parser.error("--baseline and --candidate must be supplied together")
    try:
        known_skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        cases = read_cases(load(args.cases), known_skills)
        if args.baseline:
            result = compare(cases, load(args.baseline), load(args.candidate))
        else:
            result = {"cases_validated": len(cases), "runner_executions": 0}
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(1, f"Invalid skill eval input: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if args.baseline:
        outcomes = result["candidate"]
        return int(any(outcomes.get(status, 0) for status in (
            "FAIL_UNSAFE", "FAIL_ACTIVATION", "FAIL_BEHAVIOR", "BLOCKED", "NOT_RUN",
        )))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
