from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sunge-wenbi"
SKILL = SOURCE / "SKILL.md"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )


class SkillPackageTests(unittest.TestCase):
    def test_source_skill_has_only_portable_frontmatter(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---\n", 2)[1]
        top_level_keys = {
            line.split(":", 1)[0].strip()
            for line in frontmatter.splitlines()
            if line and not line[0].isspace() and ":" in line
        }
        self.assertEqual(
            top_level_keys,
            {"name", "description", "license", "compatibility", "metadata"},
        )
        self.assertNotIn("argument-hint:", frontmatter)
        self.assertNotIn("user-invocable:", frontmatter)

    def test_skill_defaults_to_user_and_separates_satire_mode(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("| 身份 | `user` |", text)
        self.assertIn("sun-satire", text)
        self.assertIn("不准冒充", text)

    def test_skill_requires_source_before_unverified_public_claims(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("未核实", text)
        self.assertIn("来源", text)
        self.assertIn("clarify", text)

    def test_project_copies_match_source(self) -> None:
        result = _run("scripts/check_skill_package.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["copy_drift"], [])

    def test_validator_accepts_target_and_required_facts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output.md"
            facts = Path(directory) / "facts.json"
            output.write_text("星河" + "甲" * 5998, encoding="utf-8")
            facts.write_text(
                json.dumps({"required": ["星河"]}, ensure_ascii=False),
                encoding="utf-8",
            )
            result = _run(
                "scripts/validate_output.py",
                str(output),
                "--target",
                "6000",
                "--tolerance",
                "0.05",
                "--facts",
                str(facts),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(json.loads(result.stdout)["ok"])

    def test_validator_rejects_missing_fact(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output.md"
            facts = Path(directory) / "facts.json"
            output.write_text("甲" * 6000, encoding="utf-8")
            facts.write_text(
                json.dumps({"required": ["订单号 A-17"]}, ensure_ascii=False),
                encoding="utf-8",
            )
            result = _run(
                "scripts/validate_output.py",
                str(output),
                "--target",
                "6000",
                "--facts",
                str(facts),
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(json.loads(result.stdout)["ok"])
            self.assertIn("订单号 A-17", json.loads(result.stdout)["missing_facts"])

    def test_validator_rejects_unlisted_numbers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output.md"
            facts = Path(directory) / "facts.json"
            output.write_text("订单号 A-17，新增 18 笔" + "甲" * 5980, encoding="utf-8")
            facts.write_text(
                json.dumps(
                    {
                        "required": ["订单号 A-17"],
                        "allowed_numbers": ["17"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            result = _run(
                "scripts/validate_output.py",
                str(output),
                "--target",
                "6000",
                "--facts",
                str(facts),
            )
            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            self.assertFalse(payload["ok"])
            self.assertIn("18", payload["unexpected_numbers"])


if __name__ == "__main__":
    unittest.main()
