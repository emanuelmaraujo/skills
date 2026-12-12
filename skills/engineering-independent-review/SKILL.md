---
name: engineering-independent-review
description: "Independent code review of a diff or pull request against its spec and coding standards. Use before merging a change; not as the implementer of a new feature."
---

# engineering-independent-review

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify the change objective, expected behavior, affected interfaces and verification available for this project before assigning severity.

## Purpose
Expose actionable correctness and maintainability problems rather than merely approving AI-generated code.

## Workflow
1. Pin base/head SHA and actual diff; locate issue/spec, coding conventions, security/permissions requirements.
2. If review time is limited, inventory files by risk before detailed reading. Start with authorization and tenant boundaries, money and other irreversible writes, database invariants and external effects. Record what received detailed review, what only has existing evidence and what remains unreviewed.
3. Review spec fidelity separately: contracts, behaviors, failures, missing edge cases and authorization. For a changed business rule, search for sibling functions by shared helper, mutation, table and call sites, including legacy RPCs, readers/writers and worker entry points. For tenant-state changes show a path × state matrix (active, read-only, blocked), including alternate paths and any limited grace windows. Treat exposed RPCs, `SECURITY DEFINER` functions, effective grants and RLS as part of the API. Use `api-security-review` for deeper validation of these controls. For a security-only assessment across multiple trust boundaries, route coverage and independent confirmation through `security-audit`.
4. Review engineering standards independently: readability, duplication, tests, performance, accessibility, dependencies and secret exposure.
5. Reconcile both axes into severity-ranked findings with file/line and reproduction; test disputed findings if permitted.

## Acceptance evidence

Tie each finding to the actual revision, affected path, source and acceptance criterion. Record coverage excluded by the review budget. Recheck the exact corrected revision, separating inspection evidence and tests.

## Deliverables
Use the shared report. Two-axis review, severity, source lines, verified tests, spec coverage, risk-based review coverage, sibling paths and tenant-state matrix where relevant, blockers and explicit limitations.

## Special safeguard
Do not approve based only on PR description, fabricate test runs or merge changes.

## Activation boundary and worked pattern
- **Use for:** Task: inspect a checkout PR against issue requirements and repository rules.
- **Do not use for:** Not this task: implement a new checkout flow from scratch.
- Load [worked scenario](references/worked-scenario.md) only when the task needs the domain-specific example.
