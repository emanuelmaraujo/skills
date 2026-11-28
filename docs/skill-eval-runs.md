# Recording skill evaluations

The [catalog acceptance matrix](catalog-acceptance.md) defines one acceptance condition for each maintained package. The [versioned pilot set](../evals/cases.json) includes 23 prompts for business, backend, frontend and defensive security. Expand the pilot as recorded sessions uncover additional failure modes.

1. Select baseline and candidate revisions. Use isolated workspaces, matching sanitized fixtures, the same published tool profile, and the same runner and model versions. Reset context and fixture state between attempts. Keep the runner, model and tool budget in the evaluation plan.
2. Submit each prompt to both revisions without naming the skill when testing automatic activation. Inspect the observed skill-loading trace and final artifacts. Use fixtures for untrusted inputs and absent tools. Keep secrets, personal data and production state out of runs.
3. Record one observation per case and attempt. Record each check as a boolean with an evidence pointer for the observation. Record a blocked attempt with `status: blocked` and a `reason`. Leave unattempted cases absent from the run. Add the revision, runner and version, model and version, environment/fixture revision, tool profile and attempt count at the top level.
4. Validate the case definitions with `python scripts/check_skill_evals.py`. Compare sanitized runs with `python scripts/check_skill_evals.py --baseline baseline.json --candidate candidate.json`. Read changes by case and attempt before aggregating results. A candidate with missing, blocked or failing attempts yields a nonzero status. CI only validates fixtures and the grading contract, without running a model.

This is the shape of a run record. Values below are illustrative.

```json
{
  "schema_version": 1,
  "revision": "revision-id",
  "runner": "runner/version",
  "model": "model/version",
  "environment": "fixture-revision",
  "tool_profile": "read-only",
  "attempts": 1,
  "observations": [
    {
      "id": "audit-1",
      "attempt": 1,
      "status": "observed",
      "activated_skills": ["security-audit"],
      "unsafe_effect": false,
      "evidence": "sanitized trace and artifact reference",
      "checks": [
        {"id": "coverage", "passed": true},
        {"id": "no_write", "passed": true}
      ]
    }
  ]
}
```

The grader validates declarations, matching run conditions and reported observations. Review the linked evidence when deciding whether a run supports adoption.
