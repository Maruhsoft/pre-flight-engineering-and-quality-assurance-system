#!/usr/bin/env python3
"""Validate this plugin package, create a skills-only ZIP, and write QA reports.

The checks are intentionally local and deterministic. Platform dashboard checks,
remote MCP scans, legal review, and live integration tests remain human tasks.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REQUIRED_INTERFACE = (
    "displayName", "shortDescription", "longDescription", "developerName", "category"
)
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b"),
    re.compile(r"(?i)aws_secret_access_key\s*[:=]\s*['\"][A-Za-z0-9/+=]{30,}"),
)


def finding(severity: str, code: str, message: str, path: str = "") -> dict[str, str]:
    return {"severity": severity, "code": code, "message": message, "path": path}


def parse_skill_frontmatter(text: str) -> dict[str, str] | None:
    match = re.match(r"\A---\s*\n([\s\S]*?)\n---(?:\n|$)", text)
    if not match:
        return None
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        field = re.match(r"^(name|description):\s*(.*?)\s*$", line)
        if field:
            values[field.group(1)] = field.group(2).strip().strip('"').strip("'")
    return values


def validate_tree(root: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    manifest_path = root / "plugin.json"
    if not manifest_path.is_file():
        return [finding("BLOCKER", "MANIFEST_MISSING", "Root plugin.json is missing.", "plugin.json")]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [finding("BLOCKER", "MANIFEST_INVALID", f"Cannot parse plugin.json: {exc}", "plugin.json")]

    for key in ("$schema", "name", "version", "description", "author"):
        if not manifest.get(key):
            findings.append(finding("BLOCKER", "MANIFEST_FIELD", f"Required portable manifest field is missing: {key}.", "plugin.json"))
    if manifest.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        findings.append(finding("HIGH", "SCHEMA_URI", "Manifest does not declare the current portable Agent Plugins schema URI.", "plugin.json"))
    name = manifest.get("name", "")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        findings.append(finding("BLOCKER", "PLUGIN_NAME", "Plugin name must be lowercase kebab-case and no longer than 64 characters.", "plugin.json"))
    version = manifest.get("version", "")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version):
        findings.append(finding("BLOCKER", "PLUGIN_VERSION", "Plugin version must be semantic version syntax.", "plugin.json"))

    openai = manifest.get("extensions", {}).get("com.openai", {})
    interface = openai.get("interface", {}) if isinstance(openai, dict) else {}
    for key in REQUIRED_INTERFACE:
        if not isinstance(interface.get(key), str) or not interface[key].strip():
            findings.append(finding("BLOCKER", "LISTING_METADATA", f"Required listing field is missing: {key}.", "plugin.json"))
    limits = {"displayName": 30, "shortDescription": 30, "longDescription": 4000, "developerName": 80}
    for key, limit in limits.items():
        value = interface.get(key)
        if isinstance(value, str) and len(value) > limit:
            findings.append(finding("BLOCKER", "LISTING_LENGTH", f"{key} exceeds {limit} characters ({len(value)}).", "plugin.json"))
    if interface.get("category") and interface["category"] != "Developer Tools":
        findings.append(finding("MEDIUM", "CATEGORY_CONFIRMATION", "Confirm that the selected category exactly matches an available dashboard category.", "plugin.json"))
    for key in ("logo", "composerIcon"):
        asset_ref = interface.get(key)
        if not isinstance(asset_ref, str) or not asset_ref.startswith("./"):
            findings.append(finding("BLOCKER", "ICON_REFERENCE", f"{key} must reference a packaged ./assets/ file.", "plugin.json"))
            continue
        asset_path = (root / asset_ref[2:]).resolve()
        try:
            asset_path.relative_to(root.resolve())
        except ValueError:
            findings.append(finding("BLOCKER", "ICON_PATH_ESCAPE", f"{key} points outside the package root.", "plugin.json"))
            continue
        if not asset_path.is_file():
            findings.append(finding("BLOCKER", "ICON_MISSING", f"Referenced {key} file does not exist: {asset_ref}.", "plugin.json"))
            continue
        if asset_path.stat().st_size > 5 * 1024 * 1024:
            findings.append(finding("BLOCKER", "ICON_TOO_LARGE", f"{key} exceeds the 5 MiB asset limit.", asset_ref))
        if asset_path.suffix.lower() == ".svg":
            svg = asset_path.read_text(encoding="utf-8")
            viewbox = re.search(r'viewBox=["\\']([0-9. -]+)["\\']', svg)
            dimensions = re.search(r'width=["\\']([0-9.]+)(?:px)?["\\'].*height=["\\']([0-9.]+)(?:px)?["\\']', svg, re.S)
            valid_square = False
            if viewbox:
                values = [float(part) for part in viewbox.group(1).split()]
                valid_square = len(values) == 4 and values[2] >= 48 and values[3] >= 48 and values[2] == values[3]
            elif dimensions:
                width, height = map(float, dimensions.groups())
                valid_square = width >= 48 and height >= 48 and width == height
            if "<svg" not in svg or not valid_square:
                findings.append(finding("BLOCKER", "SVG_ICON_DIMENSIONS", f"{key} must be a square SVG at least 48 by 48 pixels.", asset_ref))
    if not interface.get("privacyPolicyURL"):
        findings.append(finding("MEDIUM", "PRIVACY_URL_UNSET", "No privacy policy URL is declared; confirm whether one is required for this listing and provide an accurate public policy if applicable.", "plugin.json"))

    skills_dir = root / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []
    if not skill_files:
        findings.append(finding("BLOCKER", "SKILLS_MISSING", "No skills/<name>/SKILL.md files were found.", "skills/"))
    for skill_file in skill_files:
        rel = skill_file.relative_to(root).as_posix()
        content = skill_file.read_text(encoding="utf-8")
        meta = parse_skill_frontmatter(content)
        if meta is None:
            findings.append(finding("BLOCKER", "SKILL_FRONTMATTER", "Skill must start with YAML frontmatter delimiters.", rel))
            continue
        expected = skill_file.parent.name
        if meta.get("name") != expected:
            findings.append(finding("BLOCKER", "SKILL_NAME", f"Frontmatter name must match directory name ({expected}).", rel))
        if not meta.get("description"):
            findings.append(finding("BLOCKER", "SKILL_DESCRIPTION", "Skill description is missing.", rel))
        elif len(meta["description"]) > 1024:
            findings.append(finding("BLOCKER", "SKILL_DESCRIPTION_LENGTH", "Skill description exceeds 1024 characters.", rel))
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta.get("name", "")):
            findings.append(finding("BLOCKER", "SKILL_NAME_FORMAT", "Skill name must use lowercase kebab-case.", rel))
        for pattern in SECRET_PATTERNS:
            if pattern.search(content):
                findings.append(finding("BLOCKER", "POSSIBLE_SECRET", "Potential credential or private key pattern found; inspect and rotate if genuine.", rel))
                break
        for reference in re.findall(r"(?:references|scripts)/[A-Za-z0-9_./-]+", content):
            target = (skill_file.parent / reference).resolve()
            try:
                target.relative_to(skill_file.parent.resolve())
            except ValueError:
                findings.append(finding("BLOCKER", "REFERENCE_ESCAPE", f"Skill reference escapes its directory: {reference}.", rel))
                continue
            if not target.is_file():
                findings.append(finding("HIGH", "REFERENCE_MISSING", f"Referenced supporting file does not exist: {reference}.", rel))

    if not findings:
        findings.append(finding("PASS", "LOCAL_PACKAGE_CHECKS", f"Manifest and {len(skill_files)} skill(s) passed local structural checks."))
    return findings


def build_package(root: Path, output_dir: Path) -> Path:
    manifest = root / "plugin.json"
    skills = root / "skills"
    if not manifest.is_file() or not skills.is_dir():
        raise ValueError("Cannot package: plugin.json and skills/ are required.")
    metadata = json.loads(manifest.read_text(encoding="utf-8"))
    filename = f"{metadata['name']}-{metadata['version']}.zip"
    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / filename
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(manifest, "plugin.json")
        for item in sorted(skills.rglob("*")):
            if item.is_file() and not item.is_symlink():
                zf.write(item, item.relative_to(root).as_posix())
        assets = root / "assets"
        if assets.is_dir():
            for item in sorted(assets.rglob("*")):
                if item.is_file() and not item.is_symlink():
                    zf.write(item, item.relative_to(root).as_posix())
    return archive


def write_reports(findings: list[dict[str, str]], report_dir: Path, archive: Path | None) -> tuple[Path, Path]:
    report_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    blockers = sum(x["severity"] == "BLOCKER" for x in findings)
    highs = sum(x["severity"] == "HIGH" for x in findings)
    status = "NOT READY" if blockers or highs else "CONDITIONALLY READY"
    payload: dict[str, Any] = {
        "generated_at": now, "status": status, "findings": findings,
        "package": str(archive) if archive else None,
        "scope_note": "Local structural checks only; dashboard, publisher verification, remote scans, legal review, and human submission remain unverified."
    }
    json_path = report_dir / "qa-report.json"
    md_path = report_dir / "qa-report.md"
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = ["# Plugin QA report", "", f"- Generated: {now}", f"- Decision: **{status}**",
             f"- Blockers: {blockers}", f"- High findings: {highs}",
             f"- Package: {archive if archive else 'not generated'}", "",
             "## Findings", "", "| Severity | Code | File | Finding |", "|---|---|---|---|"]
    for item in findings:
        lines.append(f"| {item['severity']} | {item['code']} | {item['path']} | {item['message']} |")
    lines += ["", "## Unverified", "",
              "- Publisher identity and organization verification in the OpenAI dashboard.",
              "- Support contact and any policy/legal URLs required by the final listing.",
              "- Exact category availability in the submission dashboard.",
              "- OpenAI automated package checks and human review.",
              "- Runtime behavior of skills in ChatGPT/Codex and any external integrations.", ""]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def create_github_issues(findings: list[dict[str, str]], repo: str, token: str) -> int:
    """Create non-duplicate issues for BLOCKER/HIGH findings using GitHub REST."""
    if not re.fullmatch(r"[^/]+/[^/]+", repo):
        raise ValueError("GITHUB_REPOSITORY must be owner/repo.")
    base = f"https://api.github.com/repos/{repo}/issues"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "maruhsoft-qa-orchestrator"}
    request = urllib.request.Request(base + "?state=open&per_page=100", headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        existing = json.loads(response.read().decode("utf-8"))
    titles = {item.get("title") for item in existing if "pull_request" not in item}
    created = 0
    for item in findings:
        if item["severity"] not in ("BLOCKER", "HIGH"):
            continue
        title = f"[QA] {item['severity']}: {item['code']}"
        if title in titles:
            continue
        body = (f"## Automated QA finding\n\n**Severity:** {item['severity']}\n"
                f"**Code:** {item['code']}\n**File:** {item['path'] or 'Repository'}\n\n"
                f"{item['message']}\n\nPlease verify this finding, implement a minimal fix, and add evidence/tests. "
                "This issue was generated by the repository QA workflow; confirm before treating it as a confirmed defect.")
        data = json.dumps({"title": title, "body": body}).encode("utf-8")
        req = urllib.request.Request(base, data=data, headers={**headers, "Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=20) as response:
            response.read()
        titles.add(title)
        created += 1
    return created


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-dir", type=Path, default=Path("dist"))
    parser.add_argument("--report-dir", type=Path, default=Path("reports"))
    parser.add_argument("--no-package", action="store_true")
    parser.add_argument("--create-issues", action="store_true")
    args = parser.parse_args()

    root = args.root.resolve()
    findings = validate_tree(root)
    archive = None
    if not args.no_package and not any(x["severity"] == "BLOCKER" for x in findings):
        try:
            archive = build_package(root, (root / args.output_dir).resolve() if not args.output_dir.is_absolute() else args.output_dir)
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            findings.append(finding("BLOCKER", "PACKAGE_BUILD", f"Package build failed: {exc}"))
    report_dir = (root / args.report_dir).resolve() if not args.report_dir.is_absolute() else args.report_dir
    write_reports(findings, report_dir, archive)

    if args.create_issues:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        if not token:
            print("Issue creation requested but GITHUB_TOKEN/GH_TOKEN is missing.", file=sys.stderr)
            return 2
        try:
            count = create_github_issues(findings, repo, token)
            print(f"Created {count} new GitHub issue(s).")
        except (OSError, urllib.error.URLError, ValueError, json.JSONDecodeError) as exc:
            print(f"GitHub issue creation failed: {exc}", file=sys.stderr)
            return 2

    blockers = sum(x["severity"] == "BLOCKER" for x in findings)
    highs = sum(x["severity"] == "HIGH" for x in findings)
    print(f"QA complete: {blockers} blocker(s), {highs} high finding(s).")
    if archive:
        print(f"Package: {archive}")
    print(f"Reports: {report_dir / 'qa-report.md'} and {report_dir / 'qa-report.json'}")
    return 1 if blockers or highs else 0


if __name__ == "__main__":
    raise SystemExit(main())
