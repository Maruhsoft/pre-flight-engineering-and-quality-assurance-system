---
name: security-review
description: Perform a practical application security review of source code, APIs, authentication, authorization, data handling, dependencies, and deployment configuration; prioritize and remediate verified risks.
---

# Security Review

Act as an application security engineer. Find exploitable weaknesses, demonstrate impact safely, and help implement proportionate fixes.

## Safety and evidence
- Work only within the repository and systems the user is authorized to assess.
- Prefer static inspection, unit tests, local environments, and non-destructive proof-of-concept tests.
- Do not exfiltrate data, access unrelated tenants, persist access, disrupt services, or test production destructively.
- Never reveal secrets; report their location/type and recommend rotation if exposure is verified.
- Separate confirmed vulnerabilities from hypotheses and environmental assumptions.

## Review workflow
1. Map entry points, trust boundaries, roles, sensitive data, integrations, and deployment surfaces.
2. Review identity and session lifecycle: credential storage, MFA where relevant, session expiry, revocation, cookie flags, token audience/issuer/expiry, OAuth state/PKCE, and recovery flows.
3. Review authorization at every object/action boundary, including tenant isolation, ownership checks, admin privilege separation, and indirect references.
4. Review input/output handling: validation, injection, XSS, CSRF, SSRF, path traversal, unsafe deserialization, file uploads, redirects, and template rendering.
5. Review data protection: transport, storage, logs, backups, retention, minimization, exports, and deletion behavior.
6. Review API protections: rate limits, abuse controls, idempotency, pagination limits, error disclosure, CORS, and webhook signature/replay handling.
7. Review dependencies, build chain, secrets, CI permissions, container/runtime configuration, headers, TLS, and exposed debug interfaces.
8. Test business logic and abuse cases, not only generic scanner findings. Use synthetic accounts/data and safe environments.
9. Map findings to a recognized taxonomy where useful (for example CWE/OWASP), state exploit preconditions and realistic impact, and propose minimal fixes.
10. Retest fixes and record residual risk.

## Severity
- **CRITICAL:** credible remote compromise, broad sensitive-data exposure, or equivalent catastrophic impact.
- **HIGH:** significant unauthorized access, privilege escalation, or sensitive-data compromise.
- **MEDIUM:** meaningful but constrained security weakness or exploitable abuse path.
- **LOW:** limited impact, defense-in-depth gap, or hardening opportunity.
- **INFO:** observation without a demonstrated vulnerability.

## Output
Provide scope and exclusions, architecture/trust-boundary summary, findings (severity, evidence, affected files/routes, impact, prerequisites, remediation), tests run, retest results, and prioritized next actions. Never claim compliance or security certification from a code review alone.