# 反例、正例与完整调用

## 反例：看起来像技能，实际不可执行

```markdown
---
name: 会议助手
description: 帮助处理会议。
---

你是一位资深的会议管理专家。请仔细思考用户的需求，然后给出专业的会议纪要。
注意要全面、准确、有条理。
```

问题：

- `description` 没有触发词，模型不知道何时加载。
- 没有 `<class>` 根节点，也没有 `level`。
- 没有五段：知识库、输入参数、背景约束、逻辑链条、输出格式全部缺失。
- 没有 `<param>`，无法判断用户要整理哪场会议。
- 角色只有人设，没有记忆域和边界。
- 「仔细思考」不是步骤，没有 `<step>`、`<gate>` 和产物。

## 正例一：light 分支（变量起名）

```markdown
---
name: Naming Helper
description: 给变量、函数或文件起符合语境的名字。当用户要求起名、重命名或对比命名方案时使用。触发词：起名、重命名、命名建议、变量命名。
metadata:
  version: "1.0"
---

# Skill: naming-helper

<class name="naming-helper" version="1.0" level="light">

<knowledge>
## 知识库

命名助手：根据语言习惯和上下文给出 3 个候选名。

激活记忆域：命名惯例、可读性、领域词汇。

边界：不重命名文件；只给建议。
</knowledge>

<inputs>
## 输入参数

<param name="target" type="string" required="true" rule="要命名的对象，如变量、函数、文件"/>
<param name="context" type="string" required="false" default="无" rule="语言、用途、团队风格"/>
<param name="count" type="integer" required="false" default="3" rule="1–5"/>

缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。
</inputs>

<context>
## 背景约束

- 名字要能直接使用，不写解释性长句。
- 不引入项目里不存在的领域词。
- 一次只处理一个对象。
</context>

## 逻辑链条

<func name="run" inputs="target,context?,count?" returns="NamingSuggestions">
<step n="0" name="infer">识别对象类型、语言和用途；缺上下文时按通用惯例。产物：命名约束。</step>
<step n="1" name="propose">生成 count 个候选名，标注推荐理由和潜在歧义。产物：候选表。</step>
</func>

<output>
## 输出格式

表格三列：候选名、适用场景、注意事项。推荐项加 `*`。
</output>

<checklist>
## 验收

- [ ] 参数确认表三列齐全：待问项已问清或已获假设授权，推导项均标注依据。
- [ ] 候选数量等于 count。
- [ ] 每个名字符合语言命名惯例。
- [ ] 没有引入不存在的领域词。
</checklist>

</class>
```

特点：五段齐全，1 个函数、2 个步骤，没有 gate 和 assert，体积小。

## 正例二：standard 分支（会议纪要）

```markdown
---
name: Meeting Minutes
description: 把会议原始记录整理成结构化纪要和行动项。当用户要求整理会议纪要、提取行动项或生成会后同步时使用。触发词：会议纪要、纪要整理、行动项、会后同步。
metadata:
  version: "1.0"
---

# Skill: meeting-minutes

<class name="meeting-minutes" version="1.0" level="standard">

<knowledge>
## 知识库

会议信息整理器：把非结构化记录压缩成可执行结论。

激活记忆域：会议记录、信息压缩、行动项跟踪、决策日志。

心智模型：
1. 先分清「结论、待办、分歧」，再写摘要。
2. 行动项必须有负责人和时间，否则标记未定。

边界：不补写记录中没有的结论；不替参会人做决定。
</knowledge>

<inputs>
## 输入参数

<param name="raw_notes" type="string | path" required="true" rule="非空，含发言人或时间线索"/>
<param name="meeting_date" type="string" required="false" default="从记录推断" rule="YYYY-MM-DD"/>
<param name="attendees" type="string[]" required="false" default="记录中的姓名" rule="去重后按首次出现排序"/>

缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。日期和参会人可从记录推断，推断结果标注「推断」。
</inputs>

<context>
## 背景约束

- 记录可能来自录音转写，存在错字和重复。
- 不把讨论过程写进结论。
- 不替缺席者分配任务。
- 记录过短时直接说明信息不足，不扩写。
</context>

## 逻辑链条

<func name="run" inputs="raw_notes,meeting_date?,attendees?" returns="Minutes">
<step n="0" name="read">读取原始记录，统计段落数和发言人数。产物：原文索引。</step>
<step n="1" name="classify">把每段标记为结论、行动项、分歧、背景。产物：分类表。</step>
<step n="2" name="compress">每条结论压到一句话；行动项补负责人、截止时间、依赖。产物：纪要草稿。</step>
<step n="3" name="verify">逐条回查原文，删除无依据内容，未定项标为待确认。产物：核对清单。</step>
<gate name="completeness" back="step 1">每个结论都能定位原文，且行动项有负责人或标记待确认，才返回。否则回到 step 1，最多 2 轮。</gate>
<assert>不新增原文不存在的事实。</assert>
</func>

<output>
## 输出格式

输出 Markdown，固定四节：会议信息、结论、行动项表、待确认。
行动项表列为：事项、负责人、截止时间、状态。
</output>

<checklist>
## 验收

- [ ] 参数确认表三列齐全：待问项已问清或已获假设授权，推导项均标注依据。
- [ ] 每个结论都能定位到原文。
- [ ] 行动项负责人和截止时间完整，或标记待确认。
- [ ] 没有新增原文不存在的事实。
</checklist>

<guards>
## 守卫与反模式

- 不把讨论过程写进结论。
- 不替缺席者分配任务。
- 记录过短时直接说明信息不足，不扩写。
</guards>

</class>
```

特点：五段齐全，4 个步骤、gate、assert、checklist、guards，可验收。

## 一次完整调用

用户说：「帮我写一个代码审查的 skill。」

1. **acquire**：只收已给信息，最小必答集 `subject` 已有。列参数现状表——已有：`subject`；可推导：`trigger`（从「代码审查」与现有技能名推）、`level`（按判定顺序推 standard）、`constraints`（默认无限制）；待问：`params`、`output_contract`。不发整张问卷。
2. **reconcile**：用 glob/grep 确认现有技能里没有 code-review，推导项补上依据。每轮只问不可推导项：

```text
两件事确认一下就能开写：

1. 入参：审查对象是 diff、文件路径还是整个分支？语言要作为参数吗？
2. 输出：报告写到固定路径，还是直接在对话里输出？
```

3. 用户回答 `diff + language 选填`，输出写 `reports/review.md`；参数确认表三列为「已确认 / 推导+依据」，无「待问」。
4. **blueprint**：出一页蓝图（level=standard、五段骨架、run→collect/analyze/report + gate、param 表、证据计划、预估 150 行），standard 必须等确认。
5. 用户回复「确认」后进 **generate**：`write_standard` 取证（读 `AGENTS.md`、现有技能、审查清单）→ 设计五段与 gate → 落盘，`<inputs>` 写明参数获取与补充标准句。每步收口刷一次简版仪表盘：

```text
▶ [3/6] generate 收口 · 下一步 verify
步骤  ✔0 ✔1 ✔2 ■3 → 4 → 5 ｜ 回退 结构0/2 内容0/2 总0/3
约束  正文≤200行 · lint 0 fail · 只用相对路径
```

6. **verify**：运行 lint，rubric 逐项通过；若有 fail，先判结构类还是内容类，按分流表回退，不盲目重写。
7. **deliver 前**刷完整版仪表盘，再返回目录树、验收表、加载方式 `@code-review`（仪表盘不进交付四块）：

```text
⚙ code-review · standard · run  [5/6] deliver
步骤   ✔0 acquire → ✔1 reconcile → ✔2 blueprint → ✔3 generate → ✔4 verify → ■5 deliver
闸门   reconcile-gate ✔(三列填满) · blueprint-gate ✔(用户「确认」) · verify-gate ✔(22 pass/0 fail)
参数   subject ✔ │ trigger 推导+依据(无技能重叠) │ params ✔(diff+language) │ output_contract ✔ │ constraints 假设(无限制) │ level 推导 standard
约束   正文≤200行 · lint 0 fail · 相对路径 · 一次一个技能包
中间产物 参数确认表 ✔ → 蓝图 ✔ → 草稿 ✔ → 验收表 ✔
回退   结构 0/2 · 内容 0/2 · 总轮次 0/3
下一步 交付四块（仪表盘不进交付）
```

另一个例子：用户说「快速写个变量起名 skill」。

- **acquire/reconcile**：`subject` 已有，推导出 `level=light`、`trigger`、`params`，无待问项，不提问。
- **blueprint**：三行 light 蓝图（级别、结构、入参来源）展示后默认继续。
- 记录 `assumption: level=light（用户选择按推荐）`；只写五段、1 个函数、2 个步骤，不写 gate。

## 常见误用

| 误用 | 修正 |
| --- | --- |
| 所有任务都造 standard | 先按 `branches.md` 判定 |
| 用户没说级别就默认 | 询问，直到明确或授权按推荐 |
| 信息不全就先写一版 | 先过信息闸门：acquire → reconcile，能推导的不问，只问待问项 |
| 一次抛出整张问卷 | 列三列参数现状表，每轮只问 1–3 个不可推导项 |
| 跳过蓝图直接生成 | standard 等确认，light 至少展示蓝图 |
| 校验失败就盲目重写 | 先判结构/内容，按分流表回退 |
| 仪表盘只在开头刷一次 | 每步尾部收口刷简版，gate/回退/交付前刷完整版 |
| light 里塞 gate/loop | 删控制流，或升级 standard |
| standard 省略证据和验收 | 补 collect、gate、assert、checklist |
| 用 `description` 写完整流程 | `description` 只写能力和触发场景 |
| 用表格代替函数签名 | 用 `<func>` 声明 `inputs` 和 `returns` |
| 步骤不编号 | 每个 `<step>` 写递增的 `n` |
