# 工作原理

本文说明 `skill-writer` 的设计模型、输入输出契约和执行流程。安装与使用见 [README.md](README.md)。

## 模型：技能是纯函数

`skill-writer` 把任务编译成技能包，核心签名是：

```text
f(subject, trigger, target_level, mode, upgrade_target,
  confirm_policy, params, output_contract, constraints, evidence)
  -> SkillPackage | ReviewReport | UpgradeReport
```

三个推论：

- **输出由入参和取证结果决定**；同一输入重复执行，产物结构一致。
- **证据先于结论**；引用路径、工具、命令前先确认存在。
- **信息不足不硬编**；能推导的标依据，不能推导且影响行为的先问清。

生成物是 `SKILL.md`：标签负责结构，Markdown 标题负责阅读，linter 做静态校验。

## 输入

| 参数 | 要什么 | 缺失时 |
| --- | --- | --- |
| `subject` | 一句话说清要沉淀的任务 | 必问 |
| `trigger` | 3–6 个具体触发词，与 mode 对应 | 可从 subject 推导 |
| `target_level` | `light` / `standard` | 给推荐 + 理由，问用户 |
| `mode` | `generate` / `revise` / `review` / `upgrade` / `auto` | 按触发词推断，无法判断则问 |
| `upgrade_target` | `self` / `generated` / `auto` | 仅 upgrade；auto 按上下文推断 |
| `confirm_policy` | `per-step` / `batch` | 默认 per-step |
| `params` | 名称、类型、必填、默认、校验 | 可从产物推导 |
| `output_contract` | 路径、结构、格式 | 可从任务类型推导 |
| `constraints` | 工具、权限、token 预算 | 默认无限制 |
| `evidence` | 真实文件或命令输出 | 可选，standard 需取证 |

`batch` 仅限 `generate + light`，且必须在 confirm-0 显式说「后续连续执行」；standard / revise / review 仍逐步确认。

## 模式与触发词

| 触发词 | mode | 行为 |
| --- | --- | --- |
| 写skill / skill模板 / 任务框架化 | generate | 全流程，落盘新技能与 `tests/` |
| 改skill / 补测试 / 加用例 | revise | 先读 `SKILL.md`、`references/`、`tests/`，增量修改 |
| 评审skill | review | 只读不写，交付评审报告 |
| 迭代升级 | upgrade | ≥3 轮先询问；报告覆盖结构/输入/流程 |

只说「skill测试」且未说明评审/补测试 → 先问清，不自动分派。

## 迭代升级

同一会话 ≥3 轮、连续 revise ≥2 次，或用户明确说“升级”时触发。**先询问用户，同意才升级**，不自动改文件。

| upgrade_target | 升级对象 |
| --- | --- |
| `self` | skill-writer 自身：`SKILL.md` / references / templates / tests |
| `generated` | 当前生成的 skill：`SKILL.md` / references / tests |
| `auto` | 按上下文判断，无法判断则问 |

升级报告按三个维度对齐需求与提示词：

| 维度 | 看什么 | 典型冲突 |
| --- | --- | --- |
| 结构 | 五段、标签、AOP、gate、checklist、guards、输出 | 缺段/多余段；步骤与真实使用不符 |
| 输入 | params、默认值、trigger、mode、target_level、confirm_policy | 反复补参；参数未用；触发词冲突 |
| 流程 | 步骤顺序、闸门、确认、batch、回退、测试 | 反复纠正；自动推进；卡在同一闸门 |

报告要带会话证据；一次性改主意不算冲突。用户确认后才改文件，改完跑 lint + 全量测试；self 升级同步版本与 CHANGELOG。

## 四段流水线

| 段 | 名称 | 产物 | 闸门 |
| --- | --- | --- | --- |
| F1 | 任务框架化 | 目标/约束/概念/未知 + 依赖/先后/冲突边 | 节点可溯源、无孤点、未知项闭环 |
| F2 | 框架内容化 | `f(入参) -> 产物`、参数表、步骤表、分支/兜底、蓝图 | 每步有输入/动作/产物/判据 |
| F3 | 内容框架化 | 5 切面矩阵、生成策略、审计记录 | 切面齐全、策略有理由、审计通过 |
| F4 | 测试框架 | 回归/压力用例、评估协议、测试报告 | 覆盖参数/分支/边界 |

流程：`acquire → reconcile → frame → contentize → weave → test → deliver`。

## 人工确认

run 的 step 0–5 每次切换都停，输出确认卡：

```text
▶ [N/7] <step> 完成 · 待人工确认
产物：<路径或摘要>
关键决策：<取舍>
下一步：<step>
回复「确认」继续；「改：<意见>」退回本步；「停」终止。
```

- 放行词：确认/继续/可以/OK/按此/通过。
- 沉默、含糊、答非所问 → 重复询问，不推进。
- 同一 step 被否 ≤2 次；超限 blockers。
- 无交互 → 停在第一个 confirm 闸门，返回 blockers。
- `batch` 授权后 confirm-1..5 只出仪表盘，遇 blockers 停。

## AOP 五切面

| 切面 | 关注点 | 失败处理 |
| --- | --- | --- |
| 观测 | 每步仪表盘、确认状态 | 缺字段则补 |
| 控制 | 步进、闸门、回退、停止 | 回退/blockers |
| 质量 | 双核对抗 | 复审/blockers |
| 编排 | 生成策略 | 降级单线 |
| 安全 | 权限、边界、敏感操作 | 停止 |

切面不改变核心步骤的产物定义，只增加检查与记录。

## 双核与生成策略

- **生成核 G**：按契约产出。
- **审计核 C**：找证据缺口、矛盾、越界、反例、漏分支。
- 逻辑型任务 C 偏 verifier；发散型任务 C 偏 challenger。
- 默认单 agent 角色切换；有子 agent 时可并行，主 agent 裁决。
- 审计核只读产物与契约，不读生成核的中间推理。

| 任务特征 | 策略 |
| --- | --- |
| 逻辑密度高、强顺序、可验证 | 单线主 agent |
| 发散密度高、子任务独立、方案空间大 | 并行多 agent |
| 两者都有 | 主线为主、并行为辅 |

不确定时先单线，出现真实并行收益再升级。

## 输出：五段结构

| 五段 | 写什么 |
| --- | --- |
| 知识库 | 记忆域、心智模型、能力边界 |
| 输入参数 | `param` 名称/类型/必填/默认/校验 + 缺参标准句 |
| 背景约束 | 背景、非目标、依赖、权限；标准级加 5 切面与策略 |
| 逻辑链条 | `func` + `step`；standard 加 gate/assert/审计 |
| 输出格式 | 路径、结构、格式 + 仪表盘标准句 |

标签仍为 17 个：`class`、`knowledge`、`inputs`、`param`、`context`、`func`、`step`、`gate`、`loop`、`fallback`、`call`、`assert`、`output`、`checklist`、`guards`、`example`、`note`。

## 测试与验收

标准级必须交付：

```text
tests/
├── cases/regression.yaml
├── cases/stress.yaml
└── README.md
```

压力用例覆盖空输入、矛盾、超长、越权、注入、多语言。行为用例未执行时标「待执行」，不写 pass。

验收顺序：`scripts/lint_skill.py` 0 fail → `contract.md` 第 5 节逐项判定 → 交付四块：

1. 文件树
2. `SKILL.md` 全文
3. 验收表（含四段证据与测试报告摘要）
4. 使用与风险

fail 先判类型：F1 回 step 2，F2 回 step 3，F3 回 step 4，F4 回 step 5；结构类回 step 3，内容类回 step 4；同点 ≤2、总 ≤3，超限 blockers。

## 目录

```text
skill-writer/
├── SKILL.md
├── CHANGELOG.md
├── README.md
├── HOW_IT_WORKS.md
├── references/
│   ├── framing.md
│   ├── aspects.md
│   ├── testing.md
│   ├── upgrade.md
│   ├── contract.md
│   ├── tag-vocabulary.md
│   └── examples.md
├── templates/
├── scripts/lint_skill.py
└── tests/
```
