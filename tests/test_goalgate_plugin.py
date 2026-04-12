from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins" / "goalgate" / "scripts" / "goalgate.py"


class GoalGatePluginTests(unittest.TestCase):
    def test_plugin_manifest_contains_expected_metadata(self) -> None:
        manifest_path = ROOT / "plugins" / "goalgate" / ".codex-plugin" / "plugin.json"
        manifest = json.loads(manifest_path.read_text())

        self.assertEqual(manifest["name"], "goalgate")
        self.assertEqual(manifest["interface"]["displayName"], "Goal Gate")
        self.assertEqual(manifest["skills"], "./skills/")
        self.assertIn("verifier-first", manifest["keywords"])

    def test_marketplace_points_to_goalgate_plugin(self) -> None:
        marketplace_path = ROOT / ".agents" / "plugins" / "marketplace.json"
        marketplace = json.loads(marketplace_path.read_text())

        self.assertEqual(marketplace["plugins"][0]["name"], "goalgate")
        self.assertEqual(marketplace["plugins"][0]["source"]["path"], "./plugins/goalgate")

    def test_discover_reports_repo_verifiers(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "package.json").write_text(
                json.dumps(
                    {
                        "scripts": {
                            "lint": "eslint .",
                            "test": "vitest run",
                            "test:e2e": "playwright test"
                        },
                        "devDependencies": {
                            "@playwright/test": "^1.0.0"
                        }
                    }
                )
            )
            (root / "playwright.config.ts").write_text("export default {};")

            output = subprocess.check_output(
                [sys.executable, str(SCRIPT), "discover", "--workspace", str(root), "--prompt", "fix the login button bug"],
                text=True,
            )
            payload = json.loads(output)

            self.assertEqual(payload["task_kind"], "bugfix")
            self.assertEqual(payload["verification_strength"], "strong")
            candidate_names = {candidate["name"] for candidate in payload["verifier_candidates"]}
            self.assertIn("lint", candidate_names)
            self.assertIn("test", candidate_names)
            self.assertIn("test:e2e", candidate_names)

    def test_draft_can_write_approved_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            output_path = root / ".goal-gate" / "sessions" / "saved.json"

            output = subprocess.check_output(
                [
                    sys.executable,
                    str(SCRIPT),
                    "draft",
                    "--workspace",
                    str(root),
                    "--prompt",
                    "draft release notes",
                    "--goal",
                    "Produce a concise release note draft",
                    "--criterion",
                    "The draft lists all shipped changes",
                    "--constraint",
                    "Keep the tone factual",
                    "--approved",
                    "--output",
                    str(output_path),
                ],
                text=True,
            )
            payload = json.loads(output)
            saved = json.loads(output_path.read_text())

            self.assertEqual(payload["output"], str(output_path))
            self.assertEqual(saved["approval"]["status"], "approved")
            self.assertEqual(saved["task"]["goal"], "Produce a concise release note draft")
            self.assertEqual(saved["verification"]["strength"], "warning_only")

    def test_command_requires_explicit_approval_before_work(self) -> None:
        command_path = ROOT / "plugins" / "goalgate" / "commands" / "run.md"
        command_text = command_path.read_text()

        self.assertIn("Do not edit files, start implementation, or present code changes before the user gives explicit approval.", command_text)
        self.assertIn("Warning: no reliable automated verifier was found in this repo for this task.", command_text)


if __name__ == "__main__":
    unittest.main()
