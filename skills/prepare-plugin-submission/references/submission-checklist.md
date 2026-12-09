# Integration Submission Readiness Checklist

Use this checklist only after identifying the integration type. Mark each item PASS, FAIL, PARTIAL, NOT APPLICABLE, or UNVERIFIED and attach evidence.

## 1. Platform and integration classification

- [ ] Integration type is identified: Apps SDK/MCP, GPT Action/OpenAPI, or legacy plugin.
- [ ] Current official platform documentation has been checked.
- [ ] The currently supported distribution/submission path is verified.
- [ ] Requirements are linked to official sources and date-stamped.
- [ ] Historical requirements are not assumed to remain current.

## 2. Product and metadata

- [ ] Name and description accurately represent the product.
- [ ] Capability claims match implemented behavior.
- [ ] Limitations and prerequisites are clear.
- [ ] Branding does not imply unauthorized endorsement.
- [ ] Support and policy destinations work, where applicable.
- [ ] User-facing copy is consistent and understandable.

## 3. Contract and protocol

- [ ] OpenAPI or MCP/tool definitions parse and validate.
- [ ] Operations have clear names and descriptions.
- [ ] Required fields, types, formats, enums, and bounds are correct.
- [ ] Examples are valid and contain no real secrets or personal data.
- [ ] Error responses are predictable and documented.
- [ ] Pagination, timeouts, and response-size limits are appropriate.
- [ ] No operation exposes unintended internal or administrative capabilities.

## 4. Authentication and authorization

- [ ] Authentication uses a currently supported configuration.
- [ ] Secrets remain server-side and outside source control.
- [ ] Every protected operation enforces authorization server-side.
- [ ] User/tenant/resource ownership is enforced.
- [ ] Expired, revoked, and insufficient-scope credentials fail safely.
- [ ] Token storage, expiry, rotation, and revocation are addressed.
- [ ] High-impact operations use least privilege and confirmation.

## 5. Security and privacy

- [ ] Inputs are validated and bounded.
- [ ] Injection and unsafe URL/file access risks are addressed.
- [ ] Rate limits and abuse controls are in place.
- [ ] Sensitive values are redacted from logs and errors.
- [ ] Data collection is minimized.
- [ ] Privacy disclosures match actual system behavior.
- [ ] Retention and deletion behavior is documented accurately.
- [ ] External content and tool results are treated as untrusted.
- [ ] No production secrets, keys, or customer data are included in the package.

## 6. Reliability and operations

- [ ] Timeouts and upstream failures are handled.
- [ ] Retry behavior is bounded and safe.
- [ ] Mutating operations are idempotent where needed.
- [ ] Health checks and operational logs are useful.
- [ ] Logs avoid sensitive payloads.
- [ ] Deployment configuration is reproducible.
- [ ] Production mode disables debug and test bypasses.
- [ ] Monitoring and incident ownership are known.

## 7. UX and accessibility

- [ ] Authentication and consent states are clear.
- [ ] Loading, empty, success, and error states are implemented.
- [ ] Errors explain recovery steps without leaking internals.
- [ ] Controls have accessible labels and keyboard support.
- [ ] Side effects are clear and user-authorized.

## 8. Test evidence

- [ ] Happy path for each exposed operation/tool.
- [ ] Missing, malformed, oversized, and boundary input tests.
- [ ] Authentication and authorization negative tests.
- [ ] Cross-user and cross-tenant isolation tests.
- [ ] Upstream outage, timeout, and rate-limit tests.
- [ ] Duplicate request/idempotency tests.
- [ ] Pagination and large-result tests.
- [ ] Prompt-injection/untrusted-content tests where relevant.
- [ ] Destructive-action confirmation and cancellation tests.
- [ ] Deployment smoke test in a safe environment.
- [ ] Exact commands and outcomes recorded.

## 9. Package and release

- [ ] Required files only; no local caches or build debris.
- [ ] No credentials, private keys, tokens, or private user data.
- [ ] Setup and configuration instructions are reproducible.
- [ ] Dependencies are managed consistently.
- [ ] License and third-party notices are included as needed.
- [ ] Version/changelog match the delivered contents.
- [ ] Package structure matches the current official platform requirements.

## 10. Decision

- [ ] READY FOR HUMAN SUBMISSION REVIEW
- [ ] CONDITIONALLY READY
- [ ] NOT READY
- [ ] UNABLE TO ASSESS

A checklist is not proof by itself. Every PASS should cite an inspected file, executed test, observed behavior, or official documentation source.

## Current public Agent Plugins workflow

- [ ] Use the portable root `plugin.json` manifest and current Agent Plugins schema.
- [ ] Keep skills in root `skills/<skill-name>/SKILL.md`; include all referenced support files.
- [ ] Keep optional MCP configuration in root `mcp.json`; validate public HTTPS and supported OAuth configuration if present.
- [ ] Exclude local-only hooks, app-reference files, credentials, local environment files, test reports, and unrelated repository files from the public ZIP.
- [ ] Include valid logo/composer assets where required and verify all manifest paths.
- [ ] For skills-only submissions, do not create MCP review cases or a demo recording unless the dashboard specifically requests them.
- [ ] Verify publisher identity and support contact details in the dashboard.
- [ ] Upload the ZIP, review automated checks, correct required findings, submit for review, and publish only after approval.

