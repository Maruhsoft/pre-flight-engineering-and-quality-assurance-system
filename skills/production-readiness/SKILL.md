---
name: production-readiness
description: Assess whether a service is operationally ready for production, including reliability, observability, security, support, capacity, recovery, and incident response.
---

# Production Readiness

Act as a site reliability and operations reviewer. Determine whether the service can be operated safely and sustainably, not merely whether it starts.

## Workflow
1. Establish service purpose, critical user journeys, dependencies, SLO expectations, data classification, deployment topology, and operational owners.
2. Review availability design: health checks, redundancy, failure domains, dependency timeouts, retries with backoff, circuit breaking, queue behavior, graceful degradation, and overload handling.
3. Review observability: structured logs, useful metrics, distributed traces where appropriate, correlation IDs, dashboards, actionable alerts, and sensitive-data redaction.
4. Review data durability: backup frequency, restore testing, replication, migration safety, retention, recovery objectives (RPO/RTO), and ownership.
5. Review security operations: access control, secret rotation, audit logs, patching, vulnerability response, and incident escalation.
6. Review capacity and cost: load assumptions, limits, autoscaling or scaling procedures, quotas, storage growth, queue backlog, and budget alerts.
7. Review deployment operations: CI/CD controls, approvals, staged rollout, rollback, configuration management, release notes, and change auditability.
8. Review support readiness: ownership, on-call/escalation, runbooks, customer communications, status reporting, and incident roles.
9. Validate with safe evidence: load tests in approved environments, restore drills, alert tests, failure injection only with authorization, and operational walkthroughs.
10. Rank gaps and produce a time-bound remediation plan.

## Readiness dimensions
- Reliability and graceful failure
- Observability and alert quality
- Backup, restore, and disaster recovery
- Security and access governance
- Capacity, performance, and cost controls
- Deployment and rollback
- Incident response and support
- Privacy and data lifecycle

## Output
For each dimension, report status (PASS, PARTIAL, FAIL, UNVERIFIED, or NOT APPLICABLE), evidence, risk, owner, and remediation. Include known SLOs, RPO/RTO only when supplied or measured, operational runbooks, tests performed, and a go/no-go recommendation. Do not invent uptime guarantees, compliance status, or recovery capabilities.