# Pre-Flight Engineering & Quality Assurance System

A reusable, evidence-driven quality system for reviewing software before release or platform submission. It provides structured engineering gates, risk-based testing, remediation guidance, and auditable release decisions.

## Skills

Each skill is independently usable and can be combined into a release workflow:

| Skill | Purpose |
|---|---|
| [prepare-plugin-submission](skills/prepare-plugin-submission/SKILL.md) | Review ChatGPT apps, GPT Actions, and legacy plugin integrations for submission readiness. |
| [pre-deployment-audit](skills/pre-deployment-audit/SKILL.md) | Check a specific release candidate and deployment plan before rollout. |
| [security-review](skills/security-review/SKILL.md) | Review application security, trust boundaries, and exploitable risks. |
| [api-contract-validation](skills/api-contract-validation/SKILL.md) | Validate API schemas, implementation drift, and compatibility. |
| [automated-test-coverage](skills/automated-test-coverage/SKILL.md) | Improve meaningful tests around critical behavior and regressions. |
| [production-readiness](skills/production-readiness/SKILL.md) | Assess operational reliability, observability, recovery, and support. |
| [release-quality-gates](skills/release-quality-gates/SKILL.md) | Define and enforce auditable CI/release checks. |

## Initial capability: ChatGPT app/plugin submission readiness

The `prepare-plugin-submission` skill audits a ChatGPT integration, determines which current OpenAI integration path applies, checks technical and operational readiness, helps remediate issues, and produces a submission-readiness report.

It deliberately distinguishes:
- **Apps SDK / MCP apps** — tool and UI integrations built on the current Apps SDK and MCP conventions.
- **GPT Actions** — GPT integrations described by an OpenAPI schema and configured with supported authentication.
- **Legacy ChatGPT plugins** — historical plugin format; availability and submission status must be verified against current official OpenAI documentation rather than assumed.

This repository is a quality-assurance toolkit, not a guarantee of acceptance by OpenAI or any other platform.

## Repository layout

```text
.
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── .gitignore
├── skills/
│   └── prepare-plugin-submission/
│       ├── SKILL.md
│       └── references/
│           ├── submission-checklist.md
│           └── report-template.md
└── scripts/
    └── validate_openapi.py
```

## Quick start

1. Read [the skill instructions](skills/prepare-plugin-submission/SKILL.md).
2. Apply the [submission checklist](skills/prepare-plugin-submission/references/submission-checklist.md).
3. Copy the [report template](skills/prepare-plugin-submission/references/report-template.md) for each audit.
4. For OpenAPI-based integrations, run:

   ```bash
   python3 scripts/validate_openapi.py path/to/openapi.yaml
   ```

   Install PyYAML to validate YAML files: `python3 -m pip install pyyaml`. JSON files use the Python standard library.

## Quality principles

- Verify the current platform requirements before applying them.
- Inspect before changing; preserve the existing architecture.
- Prefer small, testable, reversible fixes.
- Never invent credentials, legal claims, privacy promises, support contacts, or platform approval.
- Test authorization and tenant boundaries, not only happy paths.
- Never perform real payments or destructive production operations during an audit.
- Report what was tested, what was not tested, and what evidence supports each conclusion.

## Status

The repository starts with the ChatGPT app/plugin pre-flight workflow. Additional quality gates can be added as independent skills and scripts without weakening existing checks.

See the [initial submission review](reports/initial-review.md) for the evidence-based status and remaining human gates.

## OpenAI plugin package

The repository is also prepared as a **portable, skills-only Agent Plugins package**. The root `plugin.json` describes the package and the seven workflows are discovered from `skills/`. No MCP server is bundled.

Build and test the distributable ZIP locally:

```bash
python -m unittest discover -s tests -v
python scripts/qa_orchestrator.py --output-dir dist --report-dir reports
```

The ZIP contains `plugin.json`, `skills/`, and the declared `assets/`; the QA scripts, tests, reports, and repository documentation are excluded. The GitHub Actions workflow runs the tests and package checks on pushes, pull requests, and a weekly schedule. A manually triggered run can optionally open non-duplicate GitHub issues for BLOCKER/HIGH findings.

See [SUBMISSION-READINESS.md](SUBMISSION-READINESS.md) for the exact dashboard steps and human prerequisites. The generated ZIP is a draft package, not an approved submission. Publisher verification, support contact details, any applicable policy URLs, dashboard category selection, OpenAI automated checks, and human review remain outside repository automation.
