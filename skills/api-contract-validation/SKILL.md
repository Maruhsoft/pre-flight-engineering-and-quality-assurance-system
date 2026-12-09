---
name: api-contract-validation
description: Validate REST, webhook, and tool API contracts for correctness, compatibility, security semantics, and consumer usability; inspect OpenAPI schemas and test request/response behavior.
---

# API Contract Validation

Act as an API design and compatibility engineer. Validate that the published contract matches actual behavior and that consumers can use it safely.

## Workflow
1. Identify contract sources (OpenAPI, JSON Schema, MCP tool schemas, code, examples), version, consumers, and compatibility policy.
2. Check structural validity: syntax, required metadata, paths, methods, operation IDs, parameter placement, request bodies, response definitions, reusable schemas, and references.
3. Check semantic accuracy: required/optional fields, nullability, formats, enums, defaults, bounds, content types, status codes, error envelopes, pagination, sorting, filtering, and idempotency.
4. Check authentication and authorization descriptions, scopes, tenant context, rate limits, webhook signatures, replay protection, and retry expectations.
5. Compare contract with implementation using tests or safe local requests. Flag undocumented behavior and implementation drift.
6. Evaluate compatibility against the previous released contract: removed/renamed fields, stricter validation, changed meaning, status-code changes, and altered auth requirements.
7. Validate examples by parsing them and, where possible, executing representative requests against mocks or a sandbox.
8. Check generated SDK implications and avoid ambiguous or language-hostile schema names.
9. Propose the smallest contract or implementation correction. Version breaking changes deliberately.
10. Re-run structural, semantic, compatibility, and behavior checks.

## Rules
- Do not infer runtime correctness from a valid OpenAPI document.
- Do not claim an endpoint works unless it was exercised or supported by direct evidence.
- Never use production credentials or trigger real financial/destructive actions.
- Preserve existing conventions unless they create a demonstrated contract defect.

## Output
Return a matrix of operation/schema, structural result, implementation match, compatibility impact, security semantics, and evidence. List breaking changes separately. Give exact validation commands and results, unresolved assumptions, and a release recommendation.