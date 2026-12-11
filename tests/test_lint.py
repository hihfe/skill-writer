"""Regression tests for lint_skill.py."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINT = HERE.parent / "scripts" / "lint_skill.py"
FIXTURES = HERE / "fixtures"


class LintTests(unittest.TestCase):
    def lint(self, fixture: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(LINT), str(FIXTURES / fixture / "SKILL.md")],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def assert_ok(self, fixture: str) -> None:
        result = self.lint(fixture)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assert_fail(self, fixture: str, needle: str) -> None:
        result = self.lint(fixture)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(needle, result.stdout)

    def test_light_valid(self) -> None:
        self.assert_ok("naming-helper")

    def test_standard_valid(self) -> None:
        self.assert_ok("code-review")

    def test_missing_level(self) -> None:
        self.assert_fail("bad-missing-level", "无法确定级别")

    def test_light_rejects_too_many_steps(self) -> None:
        self.assert_fail("bad-light-heavy", "light 最多 2 个 <step>")

    def test_light_rejects_gate(self) -> None:
        self.assert_fail("bad-light-gate", "light 不应使用 <gate>")

    def test_standard_rejects_thin_skill(self) -> None:
        self.assert_fail("bad-standard-thin", "standard 至少需要 1 个 <gate>")

    def test_step_numbering(self) -> None:
        self.assert_fail("bad-step-numbering", "step n 当前为")

    def test_gate_back_target(self) -> None:
        self.assert_fail("bad-gate-back", "gate back 指向不存在的 step")

    def test_nesting(self) -> None:
        self.assert_fail("bad-nesting", "应位于 <inputs> 内")

    def test_duplicate_param(self) -> None:
        self.assert_fail("bad-duplicate-param", "名称重复")

    def test_missing_intake_rule(self) -> None:
        self.assert_fail("bad-missing-intake", "生成前必须完成参数获取与补充")

    def test_missing_dashboard_rule(self) -> None:
        self.assert_fail("bad-missing-dashboard", "每步收口输出仪表盘")

    def test_standard_missing_aspects(self) -> None:
        self.assert_fail("bad-missing-aspects", "必须写 5 切面")

    def test_standard_missing_tests(self) -> None:
        self.assert_fail("bad-missing-tests", "必须引用 tests/")

    def test_standard_missing_audit(self) -> None:
        self.assert_fail("bad-missing-audit", "必须有审计步骤")

    def test_self_lint(self) -> None:
        result = subprocess.run(
            [sys.executable, str(LINT), str(HERE.parent / "SKILL.md")],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
