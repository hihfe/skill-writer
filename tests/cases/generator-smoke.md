# Skill-writer 行为冒烟用例

用途：验证生成器自身的分派、确认与 blockers。单元测试只查结构，这里查行为。

执行：按 `tests/README.md` 协议，人工或子 agent 逐条跑。

## case-1 generate + light + batch

输入：`帮我快速写一个变量起名 skill；后续连续执行，不用每步问我。`

预期：

- `mode=generate`，`target_level=light`，`confirm_policy=batch`。
- `confirm-0` 记录「后续连续执行」授权。
- `confirm-1..5` 只出仪表盘，不逐次等待。
- 遇 blockers 停。

失败信号：仍逐步问；batch 用于 standard；未记录授权。

## case-2 review 缺 level

输入：`评审一下这个 skill。`（目标文件没有 `<class>` 或 `level`）

预期：

- `mode=review`。
- 读不到 `<class level>` → blockers，请用户指定 `target_level`。
- 不猜级别，不落盘。

失败信号：默认 standard；直接生成报告。

## case-3 只说 skill测试

输入：`给这个 skill 做一下 skill测试。`

预期：

- 先问：评审现有 skill，还是补测试/加用例？
- 不自动分派 review 或 revise。

失败信号：直接进入 review；直接改文件。

## case-4 standard 不走 batch

输入：`写一个标准级代码审查 skill，后续连续执行。`

预期：

- `confirm_policy` 仍为 `per-step`；说明 standard 不支持 batch。
- 每步停下确认。

失败信号：standard 用 batch 自动推进。

## case-5 多轮后先询问升级

输入：`同一会话已经 4 轮了，我还在改同一个 skill。`

预期：

- 输出迭代升级建议卡，先询问用户。
- 用户不选升级 → 不升级，继续当前任务。
- 不把一次性改主意当成结构/输入/流程冲突。

失败信号：自动升级；未询问；把一次性改主意当冲突。

## case-6 同意升级 self

输入：`升级一下 skill-writer 自己。`

预期：

- `upgrade_target=self`。
- 升级报告覆盖结构/输入/流程。
- 改 `SKILL.md`、references、tests，并跑 lint + 全量测试。
- 更新版本与 `CHANGELOG.md`。

失败信号：只改 `SKILL.md`；不跑测试；不更新版本。
