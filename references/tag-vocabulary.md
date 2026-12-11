# 标签词典（代码化结构）

`SKILL.md` 用一套代码化标签描述签名和逻辑。只允许下列 17 个标签：标签负责结构，Markdown 标题负责阅读。

降级：本文件不可用时，使用 `SKILL.md` `<context>` 的内联标准句，并标注「降级模式：tag-vocabulary.md」；不得跳过确认。

## 标签总表

| 标签 | 作用 | 属性 | 次数 |
| --- | --- | --- | --- |
| `<class>` | 技能根节点，包住全部内容 | `name`、`version`、`level` | 1 |
| `<knowledge>` | 知识库：记忆域、心智模型、边界 | 无 | 1 |
| `<inputs>` | 输入参数容器 | 无 | 1 |
| `<param>` | 单个入参声明，自闭合 | `name`、`type`、`required`、`rule`、`default` 可选 | ≥1 |
| `<context>` | 背景约束：背景、约束、非目标、依赖；标准级加 AOP 切面与生成策略 | 无 | 1 |
| `<func>` | 可调用函数，承载一段逻辑 | `name`、`returns`、`inputs` 可选 | ≥1 |
| `<step>` | 函数内的执行步骤 | `n`、`name` 可选 | 见级别 |
| `<gate>` | 闸门：通过判据与回退目标 | `name`、`back` | standard ≥1 |
| `<loop>` | 有界循环 | `max`、`back` | 0–2 |
| `<fallback>` | 失败、缺证据、超限时的返回 | 无 | 0–2 |
| `<call>` | 调用其他函数或脚本 | `target` | 0–N |
| `<assert>` | 必须成立的不变量 | 无 | standard ≥1 |
| `<output>` | 输出格式契约 | 无 | 1 |
| `<checklist>` | 可勾选的验收标准 | 无 | standard 必填 |
| `<guards>` | 反模式、停止条件、安全边界 | 无 | standard 必填 |
| `<example>` | 简短示例，长示例放 references | `name` 可选 | 0–3 |
| `<note>` | 参考文件或补充说明；标准级引用 `tests/` | 无 | 0–2 |

## 五段与标签的对应

| 五段 | 标签 | 写什么 |
| --- | --- | --- |
| 知识库 | `<knowledge>` | 记忆域、心智模型、能力边界 |
| 输入参数 | `<inputs>` + `<param />` | 名称、类型、必填、默认、校验；并写明参数获取与补充标准句 |
| 背景约束 | `<context>` | 任务背景、约束、非目标、依赖、权限；标准级加 5 切面表与生成策略 |
| 逻辑链条 | `<func>` + `<step>` | 顺序步骤和产物；standard 加 gate/loop/fallback/assert 与审计步骤 |
| 输出格式 | `<output>` | 路径、结构、格式、示例；并写明“每步收口输出仪表盘”标准句 |

## 参数获取与补充标准句

每个生成的技能都必须在 `<inputs>` 内写明下面这句（lint 校验 `生成前`、`推导`、`提问`、`假设` 四个关键词），可按任务补后缀，但不得删关键词：

```text
缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。
```

## 仪表盘标准句

每个生成的技能都必须在 `<output>` 内写明下面这句（lint 校验 `仪表盘`、`收口` 两个关键词）：

```text
每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；过闸门、发生回退、交付前输出完整版。
```

仪表盘本身不是标签，是对话内的文本块，格式见 `references/contract.md`。

## 标准级 AOP 与生成策略标准句

标准级技能必须在 `<context>` 内写明 5 切面与生成策略（lint 校验 `切面`、`生成策略`、`单线/并行/主线` 关键词）：

```text
## AOP 切面
| 切面 | 落点 | 失败处理 |
| 观测 | 每步仪表盘 | 补字段 |
| 控制 | gate/loop/fallback | 回退/停止 |
| 质量 | 审计核 | 复审/blockers |
| 编排 | 生成策略：单线主 agent（理由：重逻辑、强顺序、可验证） | 降级单线 |
| 安全 | guards/blockers | 停止 |
```

生成策略只能选一种并写理由：`单线主 agent`、`并行多 agent`、`主线为主、并行为辅`。

## 迭代升级标准句

技能应在 `<context>` 写明迭代升级策略：

```text
迭代升级：同一会话 ≥3 轮或连续 revise ≥2 次，先询问用户是否升级；按结构/输入/流程对齐需求与提示词。
```

## 标准级测试引用标准句

标准级技能必须在 `<note>` 或 `<output>` 内引用测试目录（lint 校验 `tests/` 与 `回归/压力` 关键词）：

```text
测试：`tests/cases/regression.yaml` 回归、`tests/cases/stress.yaml` 压力；按 `tests/README.md` 执行。
```

## 人工确认（仅 skill-writer 自身）

人工确认协议只约束 skill-writer 自身的 `run`，不是生成技能的必填结构：

- step 0–5 每个切换都有 `confirm-N` 闸门，停下等待明确回复。
- 无交互返回 blockers，不得假设同意。
- 生成的 skill 不强制 confirm 闸门；需要人工审核时，在 `<context>` 写「人工检查点：key」并自行加 gate。

## 级别规则

`<class>` 的 `level` 只能是 `light` 或 `standard`。这是**生成物**的级别；skill-writer 自身接收的入参叫 `target_level`，避免与本技能的 `<class level>` 混淆。

| 规则 | light | standard |
| --- | --- | --- |
| 必需标签 | class、knowledge、inputs、param、context、func、step、output | 同左 + gate、assert、checklist、guards |
| `<step>` 数量 | 1–2 | ≥3 |
| `<func>` 数量 | 1 | ≥1 |
| `<checklist>` | 可选 | 必填，≥3 条 |
| AOP 切面 | 不写 | `<context>` 必写 |
| `tests/` | 可选 | 必交付 |
| 正文行数 | ≤120 | ≤200 |

## 结构规则

1. `<class>` 是唯一根节点，必须最先打开、最后关闭，并带 `name`、`version`、`level`。
2. `<param>` 必须自闭合：`<param name="topic" type="string" required="true" rule="非空"/>`。
3. `<param>` 的 `required` 只能是 `true` 或 `false`；选填参数补 `default`。
4. `<func>` 必须有 `name` 和 `returns`；`inputs` 写参数名，可选参数加 `?`。
5. `<step>` 的 `n` 从 0 开始、递增且不重复；每步必须写产物。
6. `<gate>` 必须能被判定，`back` 写明回到哪个 step 或 func，目标必须存在。
7. `<loop>` 的 `max` 是正整数，`back` 是回退目标；有 `<loop>` 就应有 `<fallback>`。
8. `<call>` 的 `target` 写被调用的函数名或脚本相对路径。
9. `<assert>` 写在被约束的 `<func>` 内，一条只写一个不变量。
10. 属性名用 kebab-case，值用双引号；属性值内不再出现双引号。

## 闭合与嵌套

- 除 `<param>` 外，所有标签必须成对闭合。
- 同名标签不得嵌套自身。
- `<step>`、`<gate>`、`<loop>`、`<fallback>`、`<assert>` 放在某个 `<func>` 内。
- `<param>` 放在 `<inputs>` 内；`<context>`、`<output>`、`<checklist>`、`<guards>`、`<note>` 放在 `<class>` 内。
- 代码块和行内代码里的尖括号不参与解析，lint 会跳过。

## 最小示例

示例只示结构，验收以 `contract.md` 为准。

```markdown
<class name="note-digest" version="0.1" level="light">
<knowledge>笔记压缩器；记忆域：信息压缩/结构化写作。</knowledge>
<inputs><param name="notes" type="string" required="true" rule="非空"/>
缺参策略：生成前必须完成参数获取与补充——先推导、再提问、否则假设。</inputs>
<context>- 原文可能很短；不添加原文没有的事实。</context>
<func name="run" inputs="notes" returns="Digest">
<step n="0">读取 notes。产物：原文。</step>
<step n="1">压缩成三条结论。产物：Digest。</step>
</func>
<output>三条结论 + 来源；每步收口输出仪表盘。</output>
<checklist>- [ ] 结论有依据；格式固定；无新增事实。</checklist>
</class>
```

## 标准级片段

```markdown
<context>
## 背景约束
- 只审查变更范围。

## AOP 切面
| 切面 | 落点 | 失败处理 |
| 观测 | 每步仪表盘 | 补字段 |
| 控制 | gate 回退 | 回退/停止 |
| 质量 | 审计核 | 复审/blockers |
| 编排 | 生成策略：单线主 agent（理由：重逻辑、强顺序） | 降级单线 |
| 安全 | 只审查 diff | 停止 |
</context>

<note>
## 参考文件
- `tests/README.md`：回归与压力用例评估协议。
</note>
```

## 禁止的写法

| 写法 | 问题 |
| --- | --- |
| `<Role>`、`<FUNC>` | 标签名必须小写 |
| `<role>` | 已废弃，改用 `<knowledge>` |
| `<logic>` | 已废弃，逻辑放进 `<func>` |
| `<param name="x">` | `<param>` 必须自闭合 |
| `<step>` 缺 `n` | 步骤无法排序 |
| `<loop max="2">` 缺 `back` | 不知道回退到哪里 |
| `<class>` 出现两次 | 根节点只能有一个 |
| `level="heavy"` | 只支持 light / standard |
| 用 `<b>`、`<color>` 做样式 | 标签只表达结构 |
| 标准级省略 AOP 切面 | lint 报 `aspects` fail |
| 标准级省略 tests/ 引用 | lint 报 `tests` fail |
