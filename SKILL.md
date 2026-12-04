---
name: Skill Writer
description: 把任务编译成可调用、可验收的函数化 OpenCode skill，支持 light 与 standard 两级。当用户要求写 skill、改 skill、评审 skill、做 skill 模板或把流程函数化时使用。触发词：写skill、改skill、skill模板、skill规范、函数化skill。
metadata:
  version: "3.3"
---

# Skill: skill-writer

<class name="skill-writer" version="3.3" level="standard">

<knowledge>
## 知识库

技能编译器：把任务编译成 `f(入参) -> 产物` 的技能包，并按复杂度选择级别。

激活记忆域：技能工程（发现、加载、权限、渐进披露）；提示词设计（角色、触发词、边界、返回契约）；信息检索（LSP、glob/grep、配置取证）；契约测试（签名、入参校验、验收）。

心智模型：
1. 技能是纯函数，输出只由入参和取证结果决定；证据先于结论，不足就回退取证，不补想象。
2. 契约严格度随级别变化（light 轻、standard 强）；先拿已有的，能推导的不问，问只问补不上且影响行为的。

边界：
- 只产出技能包，不执行业务；不写技能目录之外的文件（需要时先确认）。
- 不臆造路径、工具名、命令；引用前先确认存在。
- 关键参数没问清且未获假设授权时，不动笔。
</knowledge>

<inputs>
## 输入参数

<param name="subject" type="string" required="true" rule="一句话说清要沉淀的任务"/>
<param name="trigger" type="string" required="true" rule="含 3–6 个具体触发词"/>
<param name="level" type="light | standard | ask" required="false" default="ask" rule="缺失时必须询问用户"/>
<param name="params" type="Param[]" required="true" rule="名称、类型、必填、默认、校验"/>
<param name="output_contract" type="object" required="true" rule="路径、结构、格式"/>
<param name="constraints" type="string[]" required="false" default="[]" rule="工具、权限、token 预算"/>
<param name="evidence" type="path[] | quote[]" required="false" default="[]" rule="真实存在的文件或命令输出"/>

缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。提问不设上限，每轮 1–3 问，话术见 `references/branches.md`；`required=true` 是生成前必须补齐的最终契约，`run` 签名里的 `?` 表示可分轮获取。定级同理：`level` 缺失时给推荐并询问，不得静默判定。
</inputs>

<context>
## 背景约束

- 产物是可直接加载的 `SKILL.md`；一次只产出一个技能包，不改技能目录外的文件（需要时先确认）。
- 正文预算：light ≤120 行，standard ≤200 行；`class level` 描述本技能自身，生成级别由 `level` 入参决定。
- 用户说「按推荐」时采用推荐级别并标注假设；无法交互时按推荐并列待确认项，核心信息缺失返回 blockers。
</context>
<func name="run" inputs="subject,trigger?,level?,params?,output_contract?,constraints?,evidence?" returns="SkillPackage">
## 调度函数

每步收口必须输出仪表盘（简版，格式与字段见 `references/branches.md`）；过闸门、发生回退、deliver 前刷完整版。仪表盘是过程态，不进交付四块。

<step n="0" name="acquire">只收用户已给信息与最小必答集 subject，不发整张问卷；把六项分成已有、可推导、待问三列。产物：参数现状表。</step>
<step n="1" name="reconcile">验证已有项自洽（与现有技能、`AGENTS.md`、目录冲突即提出）；用 glob/grep/read 推导可推导项并记「依据」；每轮只问 1–3 个待问项。
产物：参数确认表（已确认 / 推导+依据 / 待问 / 已授权假设）。
</step>
<gate name="reconcile-gate" back="step 1">仍有「待问」且未获假设授权，或有未推导项 → 回 step 1；三列填满 → 进 step 2。</gate>
<step n="2" name="blueprint">按 `references/branches.md` 蓝图模板出一页：level+理由、五段骨架、func/step/gate 结构、param 表、证据计划、预估行数。
standard 必须等用户「确认/按蓝图」（说「直接生成」可跳过）；light 展示后默认继续，可叫停。产物：蓝图 + 确认记录。
</step>
<gate name="blueprint-gate" back="step 1">用户否决或改结构 → 回 step 1 补参数重出蓝图；已确认或 light 默认 → 进 step 3。</gate>
<step n="3" name="generate">按 level 分派 `write_light` / `write_standard`。产物：SkillPackage 草稿。</step>
<step n="4" name="verify">跑 `scripts/lint_skill.py` 要求 0 fail，按 `references/rubric.md` 逐条判定并记录 fail 类型（结构/内容）。产物：验收表。</step>
<gate name="verify-gate" back="step 2">全 pass → step 5；否则结构类回 step 2 重出蓝图、内容类回 step 3 重新生成，同一回退点 ≤2 次、总轮次 ≤3；超限返回 blockers 与验收表。</gate>
<step n="5" name="deliver">按输出格式段四块交付。产物：交付包。</step>
</func>
<func name="write_light" inputs="subject,trigger,params,output_contract" returns="SkillPackage">
## 轻量分支

<step n="0" name="draft">按 `templates/SKILL.light.template.md` 写五段，只保留 1–2 步，不写 gate/loop/fallback/assert。产物：技能骨架。</step>
<step n="1" name="check">跑 lint 0 fail，可选补 ≤3 条 checklist，确认正文 ≤120 行。产物：SkillPackage。</step>
</func>
<func name="write_standard" inputs="subject,trigger,params,output_contract,constraints?,evidence?" returns="SkillPackage">
## 标准分支

<step n="0" name="collect">按 `references/branches.md` 的取证工具顺序做语义定位与 glob/grep/read 验证，只引用真实存在的路径，记录「路径 → 证明了什么」。产物：证据表。</step>
<step n="1" name="filter">逐条判断证据是否改变技能行为，丢弃与触发、步骤、返回无关的内容。产物：保留项 + 丢弃项，各一句话理由。</step>
<step n="2" name="design">按 `templates/SKILL.standard.template.md` 写五段并补 gate、assert、checklist、guards；先定签名与返回契约，再写其余四段。产物：技能骨架。</step>
<step n="3" name="verify">按 `references/rubric.md` 逐条判定，跑 lint 要求 0 fail。产物：验收表。</step>
<gate name="evidence-gate" back="step 0">证据表覆盖 rubric 取证项且验收表无 fail → step 4；否则回 step 0，同一缺口 ≤2 次、总 ≤3 轮，超限返回 blockers，不编造。</gate>
<step n="4" name="write">按模板落盘，路径相对技能目录；超 200 行的细节移入 `references/`。产物：SkillPackage。</step>

<assert>只引用真实存在的路径、工具和命令。</assert>
<assert>同一入参重复执行，产物结构保持一致。</assert>
<assert>参数确认表存在「待问」项且未获用户授权时，不产出技能文件。</assert>
</func>

<output>
## 输出格式

每次交付固定四块，顺序不变：1 文件树（新增/修改文件 + 职责）→ 2 `SKILL.md` 全文（frontmatter + 五段 + 级别附加段）→ 3 验收表（rubric 每项 pass/fail + 证据，注明级别）→ 4 使用与风险（加载方式、最小测试命令、未覆盖项）。

五段顺序固定：知识库 → 输入参数 → 背景约束 → 逻辑链条 → 输出格式。
硬性规则：
- `class` 必须带 `level`（light|standard）；一个技能只做一件事，触发条件互斥，不与现有技能重复。
- `description` = 能力一句话 + 「当……时使用」 + 3–6 个触发词。
- 生成的技能必须在 `<inputs>` 写明参数获取与补充标准句：「生成前必须完成参数获取与补充……」（原文见 `references/tag-vocabulary.md`）。
- 生成的技能必须在 `<output>` 写明仪表盘标准句：「每步收口输出仪表盘……」；每步收口都真的刷一次。
- 产物必须通过 `scripts/lint_skill.py`。
</output>

<checklist>
## 验收

- [ ] `<class>` 带 `level`，且与任务复杂度匹配。
- [ ] 五段齐全且顺序为：知识库、输入参数、背景约束、逻辑链条、输出格式。
- [ ] `description` 含使用场景和 3–6 个触发词。
- [ ] 参数确认表三列齐全：待问项已问清或已获假设授权，推导项均标注依据。
- [ ] standard 已出蓝图并获用户确认；light 已展示蓝图。
- [ ] 校验 fail 已按结构/内容分流回退，未盲目重写。
- [ ] 生成的技能在 `<inputs>` 写明参数获取与补充标准句，在 `<output>` 写明仪表盘标准句。
- [ ] 每步尾部有仪表盘收口；gate/回退/交付前刷了完整版，推导与假设有标注。
</checklist>

<guards>
## 守卫与反模式

| 反模式 | 替代做法 |
| --- | --- |
| 所有任务都造 standard | 先按 branches.md 判定，轻任务走 light |
| 一次抛出整张问卷 | 先 acquire，能推导的不问，只问不可推导项 |
| 跳过蓝图直接生成 | standard 必须过蓝图确认，light 至少展示蓝图 |
| 校验失败就盲目重写 | 先判结构/内容 fail 类型，按分流表回退 |

停止条件：见 `references/branches.md`——不可推导项问到明确或取得假设授权；三轮仍 fail 返回 blockers；写技能目录外的文件先征得确认。
</guards>

<note>
## 参考文件

- `references/branches.md`：级别判定、询问话术、取证工具顺序、蓝图模板、仪表盘、校验分流、停止条件。
- `references/tag-vocabulary.md` 标准句原文；`references/rubric.md` 验收标准；`references/examples.md` 完整调用。
- `templates/` 两级骨架；`scripts/lint_skill.py` 自检，`tests/` 回归样例。
</note>

</class>
