# Changelog

## v4.2

- 新增 `mode=upgrade` 与 `upgrade_target=self|generated|auto`。
- 同一会话 ≥3 轮或连续 revise ≥2 次，先询问用户；不自动升级。
- 升级报告覆盖结构/输入/流程冲突；self 与 generated 都适用。
- 新增 `references/upgrade.md`；冒烟加 case-5/6。

## v4.1

- 四段流水线：F1 任务框架化 → F2 函数契约 → F3 AOP 织入 → F4 测试框架。
- `mode=generate/revise/review/auto` 分派；触发词唯一映射，`skill测试` 先问清。
- 生成物级别改用 `target_level`；签名约定 `?`=可分轮获取，`required=true`=最终契约。
- 6 个 `confirm-N` 人工确认；`confirm_policy=batch` 仅限 generate+light 且显式授权。
- 5 切面、双核对抗、单线/并行/混合生成策略。
- `branches.md` + `rubric.md` 合并为 `contract.md`，依赖分层懒加载。
- 标准级交付 `tests/cases/regression.yaml`、`stress.yaml` 与评估协议。
- 所有文档/模板/测试 ≤200 行；lint + 全量单元测试。
