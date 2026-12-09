import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from qa_orchestrator import build_package, parse_skill_frontmatter, validate_tree


class OrchestratorTests(unittest.TestCase):
    def test_frontmatter_parses_name_and_description(self):
        parsed = parse_skill_frontmatter("---\nname: sample-skill\ndescription: A useful workflow.\n---\n# Body")
        self.assertEqual(parsed, {"name": "sample-skill", "description": "A useful workflow."})

    def test_invalid_frontmatter_is_rejected(self):
        self.assertIsNone(parse_skill_frontmatter("# Missing frontmatter"))

    def test_valid_minimal_package_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "sample-skill").mkdir(parents=True)
            (root / "assets").mkdir()
            (root / "assets" / "logo.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"></svg>')
            (root / "assets" / "composer-icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"></svg>')
            (root / "plugin.json").write_text(json.dumps({
                "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                "name": "sample-plugin", "version": "1.0.0", "description": "Sample",
                "author": {"name": "Example"},
                "extensions": {"com.openai": {"interface": {
                    "displayName": "Sample Plugin", "shortDescription": "Sample tools",
                    "longDescription": "A sample plugin.", "developerName": "Example",
                    "category": "Developer Tools", "logo": "./assets/logo.svg",
                    "composerIcon": "./assets/composer-icon.svg"
                }}}
            }))
            (root / "skills" / "sample-skill" / "SKILL.md").write_text(
                "---\nname: sample-skill\ndescription: A sample skill.\n---\n# Skill"
            )
            results = validate_tree(root)
            self.assertFalse(any(x["severity"] in ("BLOCKER", "HIGH") for x in results))

    def test_mismatched_skill_directory_is_blocker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "expected-name").mkdir(parents=True)
            (root / "plugin.json").write_text(json.dumps({
                "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                "name": "sample-plugin", "version": "1.0.0", "description": "Sample",
                "author": {"name": "Example"},
                "extensions": {"com.openai": {"interface": {
                    "displayName": "Sample Plugin", "shortDescription": "Sample tools",
                    "longDescription": "A sample plugin.", "developerName": "Example",
                    "category": "Developer Tools"
                }}}
            }))
            (root / "skills" / "expected-name" / "SKILL.md").write_text(
                "---\nname: wrong-name\ndescription: A sample skill.\n---\n# Skill"
            )
            self.assertIn("SKILL_NAME", {x["code"] for x in validate_tree(root)})

    def test_package_contains_only_manifest_and_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "sample-skill").mkdir(parents=True)
            (root / "plugin.json").write_text(json.dumps({"name": "sample-plugin", "version": "1.0.0"}))
            (root / "README.md").write_text("Do not package repository docs.")
            (root / "skills" / "sample-skill" / "SKILL.md").write_text("---\nname: sample-skill\ndescription: Sample.\n---\n# Skill")
            archive = build_package(root, root / "dist")
            import zipfile
            with zipfile.ZipFile(archive) as zf:
                self.assertEqual(set(zf.namelist()), {"plugin.json", "skills/sample-skill/SKILL.md"})


if __name__ == "__main__":
    unittest.main()
