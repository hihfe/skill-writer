"""Documentation consistency tests for the consolidated skill-writer package."""

from __future__ import annotations

import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILL = ROOT / "SKILL.md"

EXPECTED_FILES = (
    "references/framing.md",
    "references/aspects.md",
    "references/testing.md",
    "references/upgrade.md",
    "references/contract.md",
    "references/tag-vocabulary.md",
    "references/examples.md",
    "templates/SKILL.light.template.md",
    "templates/SKILL.standard.template.md",
    "scripts/lint_skill.py",
)


class DocsConsistencyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.skill_text = SKILL.read_text(encoding="utf-8")
        self.references = sorted((ROOT / "references").glob("*.md"))
        self.contract_text = (ROOT / "references" / "contract.md").read_text(encoding="utf-8")

    def test_expected_dependency_files_exist(self) -> None:
        for relative in EXPECTED_FILES:
            self.assertTrue((ROOT / relative).exists(), f"缺少依赖文件：{relative}")

    def test_no_legacy_document_references(self) -> None:
        texts = [SKILL, *self.references]
        for path in texts:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("branches.md", text, f"旧引用仍在：{path}")
            self.assertNotIn("rubric.md", text, f"旧引用仍在：{path}")

    def test_dependency_tiers_present(self) -> None:
        for keyword in ("依赖分层", "核心", "阶段", "共享", "可选", "开发", "contract.md"):
            self.assertIn(keyword, self.skill_text)

    def test_inline_degradation_keywords(self) -> None:
        for keyword in (
            "降级模式",
            "标准句",
            "蓝图最小模板",
            "lint fail 口径",
            "生成前必须完成参数获取与补充",
            "每步收口输出仪表盘",
            "生成策略",
            "tests/cases/regression.yaml",
        ):
            self.assertIn(keyword, self.skill_text)

    def test_mode_target_level_and_confirm_gates(self) -> None:
        for keyword in ("target_level", "mode"):
            self.assertIn(keyword, self.skill_text)
            self.assertIn(keyword, self.contract_text)
        for index in range(6):
            gate = f"confirm-{index}"
            self.assertIn(gate, self.skill_text)
            self.assertIn(gate, self.contract_text)

    def test_contract_sections_present(self) -> None:
        for keyword in (
            "两级对照",
            "人工确认协议",
            "通用检查",
            "分级检查",
            "条件通过",
        ):
            self.assertIn(keyword, self.contract_text)

    def test_capability_sections_present(self) -> None:
        aspects = (ROOT / "references" / "aspects.md").read_text(encoding="utf-8")
        testing = (ROOT / "references" / "testing.md").read_text(encoding="utf-8")
        framing = (ROOT / "references" / "framing.md").read_text(encoding="utf-8")
        tags = (ROOT / "references" / "tag-vocabulary.md").read_text(encoding="utf-8")
        upgrade = (ROOT / "references" / "upgrade.md").read_text(encoding="utf-8")
        self.assertIn("双核对抗", aspects)
        self.assertIn("压力用例", testing)
        self.assertIn("模式差异", testing)
        for category in ("空输入", "矛盾输入", "超长输入", "越权输入", "注入输入", "多语言输入"):
            self.assertIn(category, testing)
        self.assertIn("F1 任务框架化", framing)
        self.assertIn("F2 框架内容化", framing)
        self.assertIn("五段与标签", tags)
        self.assertIn("迭代升级", upgrade)
        for dimension in ("结构", "输入", "流程"):
            self.assertIn(dimension, upgrade)
        self.assertIn("先询问", upgrade)
        standard_tpl = (ROOT / "templates" / "SKILL.standard.template.md").read_text(encoding="utf-8")
        light_tpl = (ROOT / "templates" / "SKILL.light.template.md").read_text(encoding="utf-8")
        self.assertIn("迭代升级", standard_tpl)
        self.assertIn("迭代升级", light_tpl)

    def test_capability_index_visible(self) -> None:
        for keyword in ("双核对抗", "压力测试", "内容结构化"):
            self.assertIn(keyword, self.skill_text)

    def test_mode_behaviour_visible(self) -> None:
        for keyword in (
            "review 只读不写",
            "review 不落盘",
            "revise 先读现有",
            "缺失则 blockers",
            "references/ 与 tests/",
        ):
            self.assertIn(keyword, self.skill_text)

    def test_skill_file_within_line_budget(self) -> None:
        self.assertLessEqual(len(self.skill_text.splitlines()), 200)

    def test_all_prompt_files_within_200_lines(self) -> None:
        paths = sorted(ROOT.glob("*.md"))
        paths += sorted((ROOT / "references").glob("*.md"))
        paths += sorted((ROOT / "templates").glob("*.md"))
        paths += sorted((ROOT / "tests").rglob("*.py"))
        paths += sorted((ROOT / "tests" / "fixtures").rglob("*.md"))
        paths += sorted((ROOT / "tests" / "fixtures").rglob("*.yaml"))
        for path in paths:
            line_count = len(path.read_text(encoding="utf-8").splitlines())
            self.assertLessEqual(
                line_count,
                200,
                f"{path.relative_to(ROOT)} 超 200 行：{line_count}",
            )


if __name__ == "__main__":
    unittest.main()
