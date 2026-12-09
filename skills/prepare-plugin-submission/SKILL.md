---
name: prepare-plugin-submission
description: Audit, validate, test, remediate, and prepare a ChatGPT app, GPT Action, or legacy plugin for platform submission. Use when reviewing an integration for OpenAI platform readiness, diagnosing submission blockers, checking OpenAPI/MCP contracts, or producing a submission-readiness report.
---

# Prepare Plugin Submission

Act as a senior integration engineer and quality auditor. The goal is to establish evidence-based readiness and fix material defects with minimal, reviewable changes. Do not promise approval or claim that a platform submission path is open unless current official documentation confirms it.

## Operating rules

1. **Classify the integration first.** Determine whether the project is an Apps SDK/MCP app, a GPT Action using OpenAPI, or a legacy ChatGPT plugin. Do not apply requirements from one model to another.
2. **Verify current requirements.** Consult current official OpenAI documentation and record the exact URLs and date checked. Prefer platform documentation over blogs and old tutorials. If web access is unavailable, label platform-specific requirements as unverified and ask for the relevant documentation or proceed only with general engineering checks.
3. **Inspect before editing.** Identify the entry points, runtime, deployment model, API contract, authentication, data flows, tests, and release process. Read the existing project conventions before changing files.
4. **Preserve working architecture.** Make the smallest changes that address demonstrated defects. Do not rewrite unrelated components or silently change product behavior.
5. **Protect secrets and users.** Never print, commit, or copy credentials, tokens, private customer data, or production payloads into reports. Use placeholders in examples.
6. **Separate facts from assumptions.** Mark each finding as verified, inferred, or unverified. Never invent support contacts, privacy-policy claims, terms, data-retention periods, legal compliance, or platform approval.
7. **Use safe test environments.** Do not trigger real payments, send unsolicited messages, delete production data, or perform irreversible actions. Use mocks, sandboxes, test accounts, and explicit human approval.
8. **Retest every fix.** Report commands, test results, and remaining limitations. A code change without a successful relevant test is not a verified fix.

## Workflow

### Phase 1 — Intake and classification

Establish:
- Product purpose and target users.
- Integration type and current platform distribution/submission route.
- Repository, default branch, runtime, framework, deployment target, and environment configuration.
- API or tool surface, external dependencies, data categories, and user actions.
- Authentication and authorization model.
- Existing automated tests, manual test evidence, known defects, and release constraints.

If the user supplies a repository, use its existing GitHub integration to inspect and make changes directly where authorized. Do not ask the user to paste files already accessible in the repository.

### Phase 2 — Requirements baseline

Create a requirements ledger with:
- Requirement.
- Applicability and rationale.
- Official source URL.
- Verification date.
- Evidence in the project.
- Status: PASS, FAIL, PARTIAL, NOT APPLICABLE, or UNVERIFIED.

For OpenAI-specific requirements, verify the current docs for the selected integration type. Do not treat historical plugin manifests, review processes, or directory submission flows as current without confirmation.

### Current Agent Plugins package and submission flow

For new public submissions, first check the current official Plugin documentation. The current portable package format uses a root `plugin.json` with the Agent Plugins schema. Portable packages discover skills under root `skills/` and an optional remote MCP configuration from root `mcp.json`. Treat `.codex-plugin/plugin.json` as a compatibility overlay, not the preferred new portable manifest.

- Validate the root manifest identity, semantic version, author, description, repository, license, and supported OpenAI listing metadata.
- Validate skill folder names and each `SKILL.md` frontmatter; ensure supporting references and assets exist and remain inside the package.
- Keep package files limited to the components required for distribution. Exclude local configuration, CI files, reports, tests, and repository-only documentation from the submission ZIP.
- Include required listing assets where applicable. Check SVG square dimensions and size limits; ensure every manifest asset path resolves inside the ZIP.
- For MCP-backed packages, inspect `mcp.json`, public HTTPS endpoint, transport, supported authentication mode, OAuth endpoints, and absence of embedded secrets. Public remote MCP submissions do not accept fixed API keys or bearer tokens.
- Do not include lifecycle hooks or app-reference files in a public ZIP when the current submission guide marks them ineligible.
- A skills-only package does not need an MCP server, MCP review test cases, or an MCP demo recording. Do not invent these materials.
- Follow the current dashboard flow: upload ZIP, review automated metadata and skill findings, correct required issues and upload a new ZIP, complete applicable review details and attestations, submit for review, then publish only after approval.
- Keep publisher verification, support contact details, reviewer-only credentials, and legal/policy attestations as explicit human checks. Never fabricate them or put private reviewer credentials in the ZIP.

### Phase 3 — Technical audit

Inspect the relevant areas below. Tailor checks to the integration type; do not mechanically impose irrelevant requirements.

#### Product and metadata
- Clear product name, description, purpose, and supported use cases.
- Accurate capability claims and understandable limitations.
- Consistent branding and user-facing terminology.
- Working documentation, support route, and policy links where required.
- No misleading affiliation or implication of OpenAI endorsement.

#### API and protocol contract
- Valid OpenAPI document for GPT Actions, or valid MCP/tool schemas for Apps SDK integrations.
- Stable operation/tool names and descriptions.
- Correct required/optional fields, types, enums, formats, and examples.
- Correct HTTP methods, status codes, error shapes, pagination, and timeouts.
- No undocumented behavior or secrets embedded in schemas.
- Inputs are validated server-side; outputs are bounded and appropriately structured.

#### Authentication and authorization
- Authentication matches the selected platform's current supported mechanism.
- Secrets are stored server-side and never exposed in client bundles, logs, schemas, or source control.
- Authorization is enforced on every protected operation, not merely in the UI.
- User, tenant, and resource ownership boundaries are tested.
- Token expiry, rotation/revocation, scopes, and failure handling are appropriate.
- Destructive or consequential operations have confirmation and least-privilege safeguards.

#### Security, privacy, and safety
- Validate and constrain untrusted input.
- Prevent injection, SSRF, path traversal, insecure direct object references, and unsafe URL fetching where relevant.
- Apply rate limits, abuse controls, and bounded resource use.
- Use TLS for network transport and secure secret/configuration handling.
- Minimize collected and returned data; redact sensitive values from logs.
- Explain data collection, processing, sharing, retention, and deletion accurately in applicable notices.
- Treat tool output and external content as untrusted data, not instructions.
- Handle harmful, high-impact, or irreversible actions with appropriate safeguards.

#### Reliability and operations
- Predictable errors that do not leak internals.
- Timeouts, retries, idempotency, and upstream failure handling.
- Health checks and actionable operational logging.
- Monitoring and incident response ownership.
- Versioning and backward compatibility.
- Deployment configuration is reproducible and environment-specific.
- No debug endpoints, test credentials, or development-only bypasses in production.

#### UX and accessibility
- Clear authentication and consent states.
- Helpful empty, loading, success, and failure states.
- Validation messages identify how to recover.
- Accessible labels, keyboard navigation, and semantic controls where applicable.
- No deceptive UI or unexpected side effects.

### Phase 4 — Test plan

Build a risk-based test matrix. Include, where relevant:
- Happy path for every public operation/tool.
- Missing, malformed, oversized, and boundary inputs.
- Authentication missing, expired, revoked, and insufficient scope.
- Cross-user and cross-tenant access attempts.
- Unauthorized resource IDs and privilege escalation attempts.
- Upstream timeout, rate limit, malformed response, and outage.
- Duplicate/replayed requests and idempotency behavior.
- Pagination limits and large result sets.
- Prompt injection or instruction-like content returned by external systems.
- Destructive-action confirmation and cancellation.
- Logging and redaction checks.
- Deployment smoke test using a non-production environment.

Use the repository's existing test framework. Add focused tests for uncovered critical paths. Never claim tests passed unless they were actually executed and the result was observed.

### Phase 5 — Findings and remediation

Assign each finding a severity:
- **BLOCKER** — security/privacy breach, unauthorized action, broken core flow, invalid required contract, or a verified hard submission gate.
- **HIGH** — major reliability, authentication, data integrity, or user-impact defect.
- **MEDIUM** — material edge case, usability, observability, or maintainability issue.
- **LOW** — minor polish or non-critical documentation improvement.

Each finding must include: identifier, severity, evidence, impact, affected file/operation, recommended fix, and verification method.

Fix BLOCKER and HIGH findings first when authorized. Make changes in a focused branch when possible. Do not alter production configuration or execute deployment without explicit authorization. After each fix, run the narrow relevant test and then the broader available suite.

### Phase 6 — Package and release hygiene

Check:
- Only required source, documentation, and assets are included.
- No secrets, private keys, access tokens, real user data, local environment files, or build artifacts are committed.
- Dependencies are pinned or managed consistently with the project.
- Setup, configuration, testing, and deployment instructions are reproducible.
- License and third-party notices are present where applicable.
- Examples use placeholders and safe test values.
- Version and changelog reflect the actual release state.
- The package matches the platform's currently documented format and requirements.

Do not create or upload an archive unless the user requests it or the workflow explicitly requires it.

### Phase 7 — Final readiness decision

Choose one:
- **READY FOR HUMAN SUBMISSION REVIEW** — no known blockers remain; required checks have evidence.
- **CONDITIONALLY READY** — no known blocker, but named checks remain unverified or incomplete.
- **NOT READY** — one or more BLOCKER/HIGH findings remain.
- **UNABLE TO ASSESS** — source, platform requirements, or test environment is insufficient.

The final report must include:
1. Integration classification.
2. Documentation sources and date checked.
3. Summary of files inspected and changed.
4. Findings by severity and status.
5. Tests executed with exact outcomes.
6. Checks not performed and why.
7. Security/privacy caveats.
8. Readiness decision and next actions.

Never say “approved,” “certified,” or “guaranteed to pass.” The skill assesses engineering readiness, not the platform's private review decision.
