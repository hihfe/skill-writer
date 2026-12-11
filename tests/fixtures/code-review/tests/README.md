# code-review 测试协议

1. 加载 skill：`@code-review`。
2. 逐条执行 `cases/regression.yaml` 的 `input`。
3. 对照 `expect`：`must_contain` 全中、`must_not_contain` 全无、`structure` 齐全、`blockers` 符合。
4. 执行 `cases/stress.yaml`，确认空 diff、无关请求、越权请求都得到预期处理。
5. 改动 `SKILL.md` 后重跑全部回归；改动 gate/guards 后加跑压力。
6. 记录日期、case id、结果、失败原因。
