# OpenAI Plugin Submission Readiness

This repository now contains a portable, skills-only Agent Plugins package. The package builder includes the root `plugin.json`, `skills/` tree, and declared `assets/` in the upload ZIP; engineering scripts, tests, repository documentation, and CI configuration stay outside the public package.

## Current package identity

- Package: `maruhsoft-engineering-qa`
- Version: `0.2.0`
- Integration: skills-only; no MCP server or external API connection is declared.
- Portable manifest: `plugin.json`
- Skills: seven workflows under `skills/`

## Required human checks before public submission

- [ ] Verify the individual or business publisher identity in the OpenAI Platform Dashboard.
- [ ] Confirm that the verified publisher is authorized to publish as **Maruhsoft**.
- [ ] Confirm the dashboard offers the exact **Developer Tools** category.
- [ ] Add accurate support contact details in the submission flow.
- [ ] Supply a public privacy policy if required for the listing; do not publish a placeholder or an inaccurate policy.
- [ ] Confirm listing copy, package contents, and license are suitable for public distribution.
- [ ] Upload the generated ZIP in the Plugins directory and review automated metadata and skill findings.
- [ ] Resolve required automated findings and upload a corrected ZIP if necessary.
- [ ] Review policy attestations and submit for review only when authorized.
- [ ] Publish only after approval and a deliberate publication decision.

## What the automated checks cover

The repository QA workflow checks portable manifest structure, listing-field presence and length, skill frontmatter, skill name/directory consistency, local skill references, obvious credential patterns, ZIP contents, and regression tests. It does not call the OpenAI submission portal, verify publisher identity, provide legal review, scan remote MCP tools, or predict approval.

## Build locally

```bash
python -m unittest discover -s tests -v
python scripts/qa_orchestrator.py --output-dir dist --report-dir reports
```

The ZIP is written to `dist/maruhsoft-engineering-qa-0.2.0.zip`. Inspect the archive before uploading.

## Official references

- [Package your plugin](https://developers.openai.com/plugins/build/plugins)
- [Upload and submit your plugin](https://developers.openai.com/plugins/deploy/submission)
- [Plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines)

Requirements checked against official documentation on 2026-12-09. Re-check the docs and dashboard immediately before submission.
