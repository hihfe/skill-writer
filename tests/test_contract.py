"""Contract tests for skill-writer's four-stage pipeline and per-step confirmation."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "SKILL.md"
CONTRACT = HERE.parent / "references" / "contract.md"


class ContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = SKILL.read_text(encoding="utf-8")

    def run_body(self) -> str:
        match = re.search(
            r'<func name="run".*?>(.*?)</func>',
            self.text,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "SKILL.md 缺少 run 函数")
        assert match is not None
        return match.group(1)

    def test_run_has_seven_steps(self) -> None:
        body = self.run_body()
        steps = [int(n) for n in re.findall(r'<step n="(\d+)"', body)]
        self.assertEqual(steps, list(range(7)))

    def test_each_transition_has_confirm_gate(self) -> None:
        body = self.run_body()
        parts = re.split(r'(?=<step n="\d+")', body)
        self.assertGreaterEqual(len(parts), 7)
        for index, part in enumerate(parts[1:]):
            if index == 6:
                break
            match = re.search(
                r'<gate name="confirm-(\d+)" back="step (\d+)">',
                part,
            )
            self.assertIsNotNone(match, f"step {index} 缺少 confirm 闸门")
            assert match is not None
            self.assertEqual(match.group(1), str(index))
            self.assertEqual(match.group(2), str(index))

    def test_exactly_six_confirm_gates(self) -> None:
        body = self.run_body()
        gates = re.findall(r'<gate name="confirm-(\d+)"', body)
        self.assertEqual(gates, [str(i) for i in range(6)])

    def test_no_auto_advance_language(self) -> None:
        body = self.run_body()
        self.assertIn("未确认不进入", body)
        self.assertIn("人工确认", body)

    def test_contract_has_confirmation_protocol(self) -> None:
        text = CONTRACT.read_text(encoding="utf-8")
        for keyword in ("人工确认", "确认卡", "无交互", "blockers", "放行词"):
            self.assertIn(keyword, text)

    def test_four_stages_present(self) -> None:
        for keyword in (
            "F1",
            "F2",
            "F3",
            "F4",
            "任务框架化",
            "框架内容化",
            "内容框架化",
            "测试框架",
        ):
            self.assertIn(keyword, self.text)

    def test_modes_and_target_level(self) -> None:
        for keyword in ("generate", "revise", "review", "target_level", "mode"):
            self.assertIn(keyword, self.text)
        for trigger in (
            "写skill（generate）",
            "改skill（revise）",
            "评审skill（review）",
            "补测试（revise）",
            "迭代升级（upgrade）",
        ):
            self.assertIn(trigger, self.text)
        self.assertNotIn("skill测试（review）", self.text)

    def test_run_signature_uses_target_level_and_mode(self) -> None:
        match = re.search(r'<func name="run" inputs="([^"]*)"', self.text)
        self.assertIsNotNone(match, "run 签名缺失")
        assert match is not None
        signature = match.group(1)
        self.assertIn("target_level?", signature)
        self.assertIn("mode?", signature)
        self.assertIn("upgrade_target?", signature)
        self.assertIn("confirm_policy?", signature)

    def test_confirm_policy_visible(self) -> None:
        for keyword in ("confirm_policy", "batch", "后续连续执行", "generate+light"):
            self.assertIn(keyword, self.text)
        contract = CONTRACT.read_text(encoding="utf-8")
        for keyword in ("confirm_policy", "batch", "per-step", "generate+light"):
            self.assertIn(keyword, contract)

    def test_upgrade_visible(self) -> None:
        for keyword in ("upgrade", "upgrade_target", "迭代升级", "≥3 轮", "先询问用户"):
            self.assertIn(keyword, self.text)
        contract = CONTRACT.read_text(encoding="utf-8")
        for keyword in ("upgrade_target", "迭代升级", "结构/输入/流程", "不自动升级"):
            self.assertIn(keyword, contract)

    def test_checklist_grouped(self) -> None:
        for keyword in ("静态验收", "行为验收"):
            self.assertIn(keyword, self.text)

    def test_degradation_inline(self) -> None:
        for keyword in ("降级模式", "标准句", "蓝图最小模板", "lint fail 口径"):
            self.assertIn(keyword, self.text)


if __name__ == "__main__":
    unittest.main()
