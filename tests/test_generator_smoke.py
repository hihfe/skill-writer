"""Static contract checks for the generator behavior smoke cases."""

from __future__ import annotations

import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILL = ROOT / "SKILL.md"
CONTRACT = ROOT / "references" / "contract.md"
CASES = HERE / "cases" / "generator-smoke.md"
README = HERE / "README.md"


class GeneratorSmokeContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.skill = SKILL.read_text(encoding="utf-8")
        self.contract = CONTRACT.read_text(encoding="utf-8")
        self.cases = CASES.read_text(encoding="utf-8")
        self.readme = README.read_text(encoding="utf-8")

    def test_smoke_cases_exist(self) -> None:
        for case in ("case-1", "case-2", "case-3", "case-4", "case-5", "case-6"):
            self.assertIn(case, self.cases)

    def test_smoke_cases_have_expectation_and_failure_signal(self) -> None:
        for section in self.cases.split("## ")[1:]:
            self.assertIn("预期", section)
            self.assertIn("失败信号", section)

    def test_batch_is_limited_to_generate_light(self) -> None:
        for keyword in ("confirm_policy", "generate+light", "后续连续执行"):
            self.assertIn(keyword, self.skill)
        self.assertIn("standard/revise/review/upgrade 不支持 batch", self.contract)

    def test_review_missing_level_blocks(self) -> None:
        self.assertIn("缺失则 blockers 并请用户指定", self.skill)

    def test_skill_test_ambiguity_asks(self) -> None:
        self.assertIn("只说「skill测试」且未说明评审/补测试→先问清", self.skill)

    def test_readme_protocol(self) -> None:
        for keyword in ("confirm-0", "blockers", "generator-smoke.md"):
            self.assertIn(keyword, self.readme)

    def test_upgrade_smoke_present(self) -> None:
        for keyword in ("迭代升级", "先询问", "结构/输入/流程"):
            self.assertIn(keyword, self.cases)


if __name__ == "__main__":
    unittest.main()
