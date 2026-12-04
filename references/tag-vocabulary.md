# 标签词典（代码化结构）

`SKILL.md` 用一套代码化标签描述签名和逻辑。只允许下列 17 个标签：标签负责结构，Markdown 标题负责阅读。

## 标签总表

| 标签 | 作用 | 属性 | 次数 |
| --- | --- | --- | --- |
| `<class>` | 技能根节点，包住全部内容 | `name`、`version`、`level` | 1 |
| `<knowledge>` | 知识库：记忆域、心智模型、边界 | 无 | 1 |
| `<inputs>` | 输入参数容器 | 无 | 1 |
| `<param>` | 单个入参声明，自闭合 | `name`、`type`、`required`、`rule`、`default` 可选 | ≥1 |
| `<context>` | 背景约束：背景、约束、非目标、依赖 | 无 | 1 |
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
| `<note>` | 参考文件或补充说明 | 无 | 0–2 |

## 五段与标签的对应

| 五段 | 标签 | 写什么 |
| --- | --- | --- |
| 知识库 | `<knowledge>` | 记忆域、心智模型、能力边界 |
| 输入参数 | `<inputs>` + `<param />` | 名称、类型、必填、默认、校验；并写明参数获取与补充标准句 |
| 背景约束 | `<context>` | 任务背景、约束、非目标、依赖、权限 |
| 逻辑链条 | `<func>` + `<step>` | 顺序步骤和产物；standard 加 gate/loop/fallback/assert |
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

仪表盘本身不是标签，是对话内的文本块，格式见 `references/branches.md`。

## 级别规则

`<class>` 的 `level` 只能是 `light` 或 `standard`。

| 规则 | light | standard |
| --- | --- | --- |
| 必需标签 | class、knowledge、inputs、param、context、func、step、output | 同左 + gate、assert、checklist、guards |
| `<step>` 数量 | 1–2 | ≥3 |
| `<func>` 数量 | 1 | ≥1 |
| `<checklist>` | 可选 | 必填，≥3 条 |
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

```markdown
<class name="note-digest" version="0.1" level="light">
<knowledge>
## 知识库
笔记压缩器，激活记忆域：信息压缩、结构化写作。
</knowledge>

<inputs>
## 输入参数
<param name="notes" type="string" required="true" rule="非空"/>
</inputs>

<context>
## 背景约束
- 原文可能很短。
- 不添加原文没有的事实。
</context>

## 逻辑链条

<func name="run" inputs="notes" returns="Digest">
<step n="0" name="read">读取 notes。产物：原文。</step>
<step n="1" name="compress">压缩成三条结论。产物：Digest。</step>
</func>

<output>
## 输出格式
输出 Markdown：三条结论 + 来源。
</output>

<checklist>
## 验收
- [ ] 结论有依据。
- [ ] 格式固定。
- [ ] 无新增事实。
</checklist>
</class>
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
