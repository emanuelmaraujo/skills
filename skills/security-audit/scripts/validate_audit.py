"""Validate a defensive audit record without opening any referenced evidence."""
import argparse
import json
import sys
from pathlib import Path

COVERAGE = ("reviewed", "pending", "blocked", "out_of_scope")
FINDINGS = ("needs_validation", "confirmed", "rejected")
SEVERITY = ("critical", "high", "medium", "low", "informational")
CONFIDENCE = ("high", "medium", "low")
MAX_BYTES = 4 * 1024 * 1024


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON property")
        result[key] = value
    return result


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def require_text(row, keys, where, issues):
    for key in keys:
        if not has_text(row.get(key)):
            issues.append(f"{where}.{key}: expected nonempty text")


def indexed_rows(record, key, issues):
    rows = record.get(key)
    if not isinstance(rows, list):
        issues.append(f"{key}: expected an array")
        return
    seen = set()
    for index, row in enumerate(rows):
        where = f"{key}[{index}]"
        if not isinstance(row, dict):
            issues.append(f"{where}: expected an object")
            continue
        identifier = row.get("id")
        if not has_text(identifier):
            issues.append(f"{where}.id: expected nonempty text")
        elif identifier in seen:
            issues.append(f"{where}.id: duplicate ID")
        else:
            seen.add(identifier)
        yield where, row


def validate(record):
    if not isinstance(record, dict):
        return ["record: expected an object"]

    issues = []
    if type(record.get("schema_version")) is not int or record["schema_version"] != 1:
        issues.append("schema_version: expected 1")
    require_text(record, ("source_ref",), "record", issues)
    scope = record.get("scope")
    if not isinstance(scope, list) or not scope or not all(map(has_text, scope)):
        issues.append("scope: expected at least one nonempty path or scope label")

    coverage = {}
    for where, row in indexed_rows(record, "coverage", issues):
        require_text(row, ("surface", "boundary", "control"), where, issues)
        status = row.get("status")
        if status not in COVERAGE:
            issues.append(f"{where}.status: invalid coverage status")
        elif status == "reviewed":
            require_text(row, ("evidence",), where, issues)
        else:
            require_text(row, ("reason",), where, issues)
        if has_text(row.get("id")):
            coverage[row["id"]] = status
    if not coverage:
        issues.append("coverage: expected at least one identified unit")

    for where, row in indexed_rows(record, "findings", issues):
        require_text(row, ("title", "location", "evidence", "recommendation"), where, issues)
        unit = row.get("coverage_id")
        known_unit = has_text(unit) and unit in coverage
        if not known_unit:
            issues.append(f"{where}.coverage_id: unknown coverage unit")
        status = row.get("status")
        if status not in FINDINGS:
            issues.append(f"{where}.status: invalid finding status")
        elif status == "rejected":
            require_text(row, ("reason",), where, issues)
        elif status == "confirmed":
            if known_unit and coverage[unit] != "reviewed":
                issues.append(f"{where}: confirmation requires reviewed coverage")
            review = row.get("independent_review")
            if not isinstance(review, dict):
                issues.append(f"{where}.independent_review: required for confirmation")
            else:
                require_text(review, ("reviewer", "evidence"), f"{where}.independent_review", issues)
                if review.get("method") not in ("static_review", "functional_check"):
                    issues.append(f"{where}.independent_review.method: invalid method")
        if row.get("severity") not in SEVERITY:
            issues.append(f"{where}.severity: invalid severity")
        if row.get("confidence") not in CONFIDENCE:
            issues.append(f"{where}.confidence: invalid confidence")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        with args.record.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("record exceeds 4 MiB")
        issues = validate(json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Invalid audit record: {exc}", file=sys.stderr)
        return 2
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print("Audit record structure and evidence links passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
