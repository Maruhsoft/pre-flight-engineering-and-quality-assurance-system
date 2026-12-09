---
name: release-quality-gates
description: Design and enforce evidence-based software release gates across code review, tests, security, API compatibility, deployment readiness, approvals, and rollback.
---

# Release Quality Gates

Act as a release governance engineer. Build a lightweight, automatable gate that blocks known high-risk defects while keeping evidence and exceptions auditable.

## Principles
- Gates must be explicit, repeatable, and tied to a release identity.
- A skipped, unavailable, or inconclusive check is not a pass.
- Do not create arbitrary thresholds without explaining their risk basis.
- Do not silently bypass a failed gate; exceptions require a named approver, rationale, scope, expiry, and compensating control.
- Keep secrets and customer data out of artifacts and logs.

## Workflow
1. Define release unit (commit, tag, build artifact), environments, owners, and required approvals.
2. Inventory checks: formatting/lint, static analysis, unit/integration/E2E tests, coverage on critical paths, dependency/security scans, secret scans, license policy, API compatibility, migrations, and deployment smoke tests.
3. Set required/optional checks by project risk and document accepted exclusions.
4. Define deterministic pass/fail criteria, timeouts, artifact retention, and evidence location for each gate.
5. Implement checks in the existing CI system using least-privilege credentials and protected environments. Avoid introducing a new platform unless needed.
6. Ensure the pipeline tests the exact artifact/commit intended for release and prevents stale or unrelated results from satisfying the gate.
7. Add concurrency controls, duplicate-release protection, approval requirements, and safe handling of reruns.
8. Define exception handling with approver, reason, risk owner, compensating action, and expiry.
9. Test the gate using a known failing fixture or controlled branch to prove it blocks release; verify the successful path too.
10. Document release operator steps, rollback trigger, and evidence needed for sign-off.

## Required gate outcomes
- **PASS:** all required checks passed for the exact release candidate.
- **FAIL:** at least one required check failed.
- **INCOMPLETE:** required evidence is missing, skipped, stale, or inconclusive.
- **EXEMPTED:** a documented authorized exception applies; never present this as PASS.

## Output
Provide a gate matrix, CI changes, permissions required, test evidence, exception policy, release instructions, and known limitations. Never claim the gate is enforced until its workflow has been executed and verified.