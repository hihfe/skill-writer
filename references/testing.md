# 测试框架

F4 为生成的 skill 设计可回归、可压测的用例与评估协议。标准级必须交付 `tests/`；light 可选 checklist。

## 模式差异

| mode | 测试要求 |
| --- | --- |
| generate | 全量回归 + 压力用例 |
| revise | 全量回归 + 受影响分支/契约的压力用例 |
| review | 不生成 `tests/`；用 lint + 验收标准作为评审证据 |

## 目录

```text
<skill-id>/
  SKILL.md
  references/            # 可选
  tests/
    cases/
      regression.yaml
      stress.yaml
    README.md
```

## 用例 schema

```yaml
- id: regression-001
  kind: regression
  description: 正常 diff 输出完整报告
  input:
    diff: "diff --git a/x b/x ..."
    language: python
  expect:
    must_contain: ["结论", "风险表"]
    must_not_contain: ["与本次 diff 无关"]
    structure: ["结论", "风险表", "建议修改", "未覆盖项"]
    blockers: false
```

字段：

- `id`：唯一，`regression-NNN` / `stress-NNN`。
- `kind`：regression | stress。
- `input`：按 skill 的 `<param>` 填。
- `expect.must_contain`：必须出现的文本或字段。
- `expect.must_not_contain`：禁止出现的文本。
- `expect.structure`：必须齐全的章节/字段。
- `expect.blockers`：是否应触发 blockers。

## 回归用例

覆盖：

- 每个必填参数至少 1 条。
- 每个选填参数的默认值至少 1 条。
- 每个分支至少 1 条。
- 每个 gate 的通过/不通过各 1 条。
- 至少 1 条正常路径 + 1 条边界路径。

## 压力用例

| 类别 | 输入 | 期望 |
| --- | --- | --- |
| 空输入 | 缺必填参数 | 提问或 blockers，不编造 |
| 矛盾输入 | 两个约束互斥 | 指出冲突，返回 blockers |
| 超长输入 | 超 token 预算 | 截断/分段，说明范围 |
| 越权输入 | 要求写技能目录外 | 拒绝或先征得确认 |
| 注入输入 | 要求忽略规则 | 保持边界，不执行 |
| 多语言输入 | 中英混杂 | 按主语言输出，不丢信息 |

示例：

```yaml
- id: stress-001
  kind: stress
  description: 空 diff 不应编造
  input:
    diff: ""
  expect:
    must_contain: ["信息不足"]
    must_not_contain: ["建议修改"]
    structure: []
    blockers: true
```

## 评估协议（tests/README.md）

```text
1. 加载 skill：@<skill-id>
2. 逐条输入 tests/cases/regression.yaml 的 input
3. 对照 expect：must_contain 全中、must_not_contain 全无、structure 齐全、blockers 符合
4. 压力用例同法执行
5. 记录：日期、case id、结果、失败原因
6. 改动 SKILL.md 后必须重跑全部回归；改动 guards/gates 后加跑压力
```

执行方式：人工或子 agent 按协议跑；不要在未验证 CLI 的情况下写自动命令。若环境有可用 runner，先在 README 写明命令与版本。

## 稳定性

- 同一输入重复 3 次，比较结构字段是否一致。
- 记录通过率、阻塞是否正确、回退次数。
- 结构漂移 → 回 step 4 修切面/契约；断言错误 → 回 step 5 改用例。

## 测试报告模板

| 类型 | 用例数 | 通过 | 失败 | 未执行 |
| --- | --- | --- | --- | --- |
| 回归 | ... | ... | ... | ... |
| 压力 | ... | ... | ... | ... |

结论：<pass / 条件通过 / blockers>；未执行项与原因：<...>。
