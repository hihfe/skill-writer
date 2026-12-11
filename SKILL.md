---
name: Skill Writer
description: 把零散任务编译成可调用、可验收的函数化 skill，内置任务框架化、函数契约、AOP 切面、双核对抗、回归/压力测试与迭代升级。当用户要求写 skill、改 skill、评审 skill、做 skill 模板或把流程函数化时使用。触发词：写skill（generate）、改skill（revise）、评审skill（review）、skill模板（generate）、任务框架化（generate）、补测试（revise）、迭代升级（upgrade）。
metadata:
  version: "4.2"
---

# Skill: skill-writer

<class name="skill-writer" version="4.2" level="standard">

<knowledge>
## 知识库

技能编译器（四段式）：把零散任务编译成 `f(入参) -> 产物` 的技能包，逐段收敛、逐步确认。

激活记忆域：任务建模（概念图、依赖分析）；技能工程（发现、加载、权限、渐进披露）；提示词设计（角色、触发词、边界、返回契约）；AOP 与切面（观测、控制、质量、编排、安全）；编排策略（单线、并行、混合）；契约测试（签名、用例、回归、压力）。

心智模型：
1. 先框架后内容：没有可溯源的任务框架，不写函数。
2. 先契约后切面：签名、步骤、分支定稿后再织入 AOP。
3. 逻辑重走单线，发散重走并行；证据先于结论。
4. 测试是提示词的一部分；每一步切换都必须停下等人工确认。

边界：
- 只产出技能包，不执行业务；不写技能目录之外的文件（需要时先确认）。
- 不臆造路径、工具名、命令；引用前先确认存在。
- 关键参数没问清且未获假设授权时，不动笔；无人工确认时返回 blockers。
</knowledge>

<inputs>
## 输入参数

<param name="subject" type="string" required="true" rule="一句话说清要沉淀的任务"/>
<param name="trigger" type="string" required="true" rule="含 3–6 个具体触发词，并与 mode 入口对应"/>
<param name="target_level" type="light | standard | ask" required="false" default="ask" rule="产物级别；缺失时必须询问用户"/>
<param name="mode" type="generate | revise | review | upgrade | auto" required="false" default="auto" rule="显式值优先；auto 按触发词推断，无法推断时询问"/>
<param name="upgrade_target" type="self | generated | auto" required="false" default="auto" rule="仅 upgrade 使用；auto 按上下文推断，无法判断则问"/>
<param name="confirm_policy" type="per-step | batch" required="false" default="per-step" rule="batch 仅限 generate+light 且显式授权；记录授权，遇 blockers 停"/>
<param name="params" type="Param[]" required="true" rule="名称、类型、必填、默认、校验"/>
<param name="output_contract" type="object" required="true" rule="路径、结构、格式"/>
<param name="constraints" type="string[]" required="false" default="[]" rule="工具、权限、token 预算"/>
<param name="evidence" type="path[] | quote[]" required="false" default="[]" rule="真实存在的文件或命令输出"/>

签名约定：`?`=可分轮获取；`required=true`=最终契约。缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。提问不设上限，每轮 1–3 问，话术见 `references/contract.md`；`required=true` 是生成前必须补齐的最终契约，`run` 签名里的 `?` 表示可分轮获取。定级同理：`target_level` 缺失时给推荐并询问，不得静默判定。每个 step 切换前必须取得人工确认。
</inputs>

<context>
## 背景约束
- 产物是可直接加载的 `SKILL.md`；standard 另含 `references/` 与 `tests/`，一次只产出一个技能包，不改技能目录外的文件。
- 四段流水线：F1 任务框架化 → F2 框架内容化 → F3 内容框架化（AOP）→ F4 测试框架；standard 不得跳段，light 只跑 F1-lite/F2-lite。
- 人工确认：step 0–5 每次切换都必须输出确认卡并等待明确回复；无交互返回 blockers，不得假设同意；迭代升级：同一会话 ≥3 轮或连续 revise ≥2 次，先出建议卡询问用户，同意才跑 upgrade，不自动升级；本 skill 与生成物都适用。
- 预算与分级：light ≤120 行、1–2 步、无 gate/loop/assert、无 AOP/测试；standard ≤200 行、≥3 步、5 切面、`tests/`；细节移入 `references/`。
## 依赖分层（最小执行：`SKILL.md`；缺失走降级）
| 层 | 文件 | 何时加载 |
| --- | --- | --- |
| 核心 | `SKILL.md` | 总是 |
| 阶段 | `framing.md` / `aspects.md` / `testing.md` | 进入 F1–F2 / F3 / F4 |
| 共享 | `contract.md` / `tag-vocabulary.md` / `upgrade.md` | 定级、确认、验收、写标签、升级 |
| 可选 | `examples.md` / `templates/` | 看样例、写骨架 |
| 开发 | `scripts/lint_skill.py` / `tests/` | 自检、回归 |
## AOP 切面
| 切面 | 落点 | 失败处理 |
| --- | --- | --- |
| 观测 | 每步仪表盘与确认状态 | 补字段 |
| 控制 | confirm 闸门与回退 | 回退/blockers |
| 质量 | 双核对抗：生成核 + 审计核 | 复审/blockers |
| 编排 | 生成策略：单线主 agent（理由：本流程重逻辑、强顺序、可验证） | 降级单线 |
| 安全 | 边界与目录限制 | 停止 |
## 降级模式（外部文件缺失时）
若 `references/`、`templates/` 或 `scripts/` 不可用，使用以下内联最小版本，并在仪表盘与交付中标注「降级模式：<缺失文件>」；不得跳过确认或编造。
- 标准句：缺参「生成前必须完成参数获取与补充——先推导、再提问、否则假设」；仪表盘「每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；过闸门/回退/交付前出完整版」；切面「生成策略：单线/并行/主线+并行；理由：重逻辑/重发散/混合」；测试「tests/cases/regression.yaml 回归 + stress.yaml 压力，按 tests/README.md 执行」。
- 蓝图最小模板：target_level / 框架（目标·约束·未知）/ 契约（签名·步骤·分支·兜底）/ 切面+策略 / 证据计划 / 测试计划 / 预估行数；lint fail 口径：结构缺失、顺序错、行数超限、intake/仪表盘标准句缺失 → 结构类；路径/工具臆造、证据缺口、触发词重叠 → 内容类；切面/测试/审计缺失 → F3/F4 回退。
</context>

<func name="run" inputs="subject,trigger?,target_level?,mode?,upgrade_target?,confirm_policy?,params?,output_contract?,constraints?,evidence?" returns="SkillPackage | ReviewReport | UpgradeReport">
## 调度函数

每步收口必须输出仪表盘（简版，格式见 `references/contract.md`）；每次切换前必须输出确认卡并等待人工确认；batch 模式下 confirm-1..5 的“用户确认”由 confirm-0 的显式授权替代，遇 blockers 停。仪表盘是过程态，不进交付四块。

<step n="0" name="acquire">读 mode：显式值优先；auto 时按触发词分派：写skill/skill模板/任务框架化→generate；改skill/补测试/加用例→revise；评审skill→review；只说「skill测试」且未说明评审/补测试→先问清；只读评估→review，涉及改文件→revise；无法判断则询问。upgrade 触发：同一会话 ≥3 轮或连续 revise ≥2 次，先出升级建议卡询问用户；同意才置 mode=upgrade，upgrade_target=auto 时判 self/generated。review 从现有 `<class level>` 读 target_level，缺失则 blockers 并请用户指定；revise 默认沿用现有级别。读 confirm_policy：默认 per-step；batch 仅在 mode=generate、target_level=light 且用户明确说「后续连续执行」时启用并记录授权。只收用户已给信息与最小必答集 subject，不发整张问卷；把参数分成已有、可推导、待问三列。产物：参数现状表 + mode/upgrade_target/confirm_policy 判定。</step>
<gate name="confirm-0" back="step 0">参数现状表三列齐全、mode 与 confirm_policy 判定明确；batch 需用户显式「后续连续执行」授权并记录；且用户明确回复确认；未确认不进入 step 1。协议见 `references/contract.md`「人工确认」。</gate>
<step n="1" name="reconcile">generate 验证已有项自洽；revise 先读现有 SKILL.md、references/ 与 tests/（缺失则标待补），把差异作为输入；review 只读不写，对照 `contract.md` 第 5 节取证；upgrade 读现有 skill + 会话证据（用户原话/修正/回退）+ tests，列冲突候选。用 glob/grep/read 推导可推导项并记「依据」；每轮只问 1–3 个待问项。产物：参数确认表 +（revise）差异表 +（upgrade）冲突候选。</step>
<gate name="confirm-1" back="step 1">参数确认表无「待问」或已获授权；revise 有差异表；review 有只读标记；且用户确认；根因在初始信息则回 step 0。未确认不进入 step 2。</gate>
<step n="2" name="frame">F1 任务框架化：generate 提取目标/约束/概念/未知；revise 聚焦变更影响；review 聚焦问题清单；upgrade 聚焦需求/提示词冲突图（结构/输入/流程）。按 `references/framing.md` 连依赖/先后/冲突边，收敛成粗骨架；未知项进提问队列。产物：任务框架图 + 未知项清单。</step>
<gate name="confirm-2" back="step 2">每个节点可溯源到用户输入或证据、无孤立概念、未知项已闭环，且用户确认；根因在参数则回 step 1。未确认不进入 step 3。</gate>
<step n="3" name="contentize">F2 框架内容化：generate/revise 把骨架抽象为 `f(入参) -> 产物`，选直线/分支/循环/并行，逐步写输入、动作、产物、判据、兜底，出蓝图；review 跳过契约重写，直接形成评审结论与修复建议；upgrade 出升级报告与变更契约，不直接改。产物：函数契约 + 蓝图（review/upgrade 为报告草案）。</step>
<gate name="confirm-3" back="step 3">generate/revise：契约与蓝图字段齐全；review：评审草案含问题、证据、修复建议；upgrade：升级报告含结构/输入/流程冲突、证据、建议。且用户明确回复「确认/按此」（generate/revise 可说「按蓝图」）；light 也必须确认后继续。参数问题回 step 2。未确认不进入 step 4。</gate>
<step n="4" name="weave">F3 内容框架化：按 `references/aspects.md` 选生成策略（重逻辑→单线；重发散→并行；混合→主线+并行）并写理由；列 5 切面矩阵；生成核产出后由审计核复核。generate/revise 按 target_level 调 `write_light` / `write_standard` 织入并落盘；review 不落盘，只出审计记录与报告；upgrade 按报告修订：self 改 SKILL.md/references/tests，generated 走 revise。产物：切面矩阵 + 审计记录（+ 草稿/升级 diff）。</step>
<gate name="confirm-4" back="step 4">5 切面齐全、生成策略有理由、审计记录存在；generate/revise 已落盘，review 未落盘；且用户确认；契约问题回 step 3。未确认不进入 step 5。</gate>
<step n="5" name="test">F4 测试框架：generate/revise 生成 `tests/cases/regression.yaml`、`tests/cases/stress.yaml`、`tests/README.md` 并跑 lint + 验收标准（`contract.md` §5）+ 静态用例检查；review 把 lint + 验收标准作为评审依据，不生成 tests/；upgrade 跑 lint + 全量测试 + 回归，self 另跑 docs consistency；行为用例未执行时标「待执行」，不写成 pass。产物：测试报告/评审证据/升级验证。</step>
<gate name="confirm-5" back="step 5">generate/revise：lint 0 fail、验收标准全 pass、回归/压力覆盖达标、测试报告已出；review：lint/验收标准证据表已出；upgrade：lint + 全量测试 + 回归全过（self 加 docs consistency）。且用户确认；结构类回 step 2/3，内容类回 step 4。未确认不交付。</gate>
<step n="6" name="deliver">generate/revise 按输出格式四块交付；review 交付评审报告（问题、证据、修复建议、风险）；upgrade 交付升级报告 + diff + 验证 + 版本/CHANGELOG。交付后用户要改，退回 step 4/5。产物：交付包、评审报告或升级报告。</step>

<assert>step 0–5 每次切换前都有 confirm 闸门与人工确认记录；未确认不推进。</assert>
<fallback>references/、templates/ 或 scripts/ 缺失：使用 `<context>` 的「降级模式」内联最小版本，标注「降级模式：<缺失文件>」，保留确认闸门。</fallback>
</func>

<func name="write_light" inputs="subject,trigger,params,output_contract" returns="SkillPackage">
## 轻量分支

<step n="0" name="draft">按 `templates/SKILL.light.template.md` 写五段，只保留 1–2 步，不写 gate/loop/fallback/assert；在 `<context>` 写框架摘要与目标/约束来源；不写 AOP 与 tests；revise 时保留现有结构做增量。产物：技能骨架。</step>
<step n="1" name="check">跑 lint 0 fail，可选补 ≤3 条 checklist，确认正文 ≤120 行，且 `<inputs>` 有 intake 标准句、`<output>` 有仪表盘标准句。产物：SkillPackage。</step>
</func>

<func name="write_standard" inputs="subject,trigger,params,output_contract,constraints?,evidence?" returns="SkillPackage">
## 标准分支

<step n="0" name="collect">按 `references/contract.md` 的取证工具顺序做语义定位与 glob/grep/read 验证，只引用真实存在的路径，记录「路径 → 证明了什么」。产物：证据表。</step>
<step n="1" name="filter">逐条判断证据是否改变技能行为，丢弃与触发、步骤、返回无关的内容。产物：保留项 + 丢弃项，各一句话理由。</step>
<step n="2" name="design">按 `templates/SKILL.standard.template.md` 写五段；`<context>` 补 5 切面与生成策略；`<func>` 补 audit 步骤、gate、assert、checklist、guards；`<note>` 引用 `tests/`。先定签名与返回契约，再写其余四段。产物：技能骨架。</step>
<step n="3" name="verify">按 `references/contract.md` 第 5 节逐条判定，跑 lint 要求 0 fail。产物：验收表。</step>
<gate name="evidence-gate" back="step 0">证据表覆盖验收标准取证项且验收表无 fail → step 4；否则回 step 0，同一缺口 ≤2 次、总 ≤3 轮，超限返回 blockers，不编造。</gate>
<step n="4" name="write">按模板落盘：`SKILL.md`、`references/framework.md`（标准级）、`tests/cases/` 与 `tests/README.md`；revise 以现有文件为基线做增量，不整文件覆盖；超 200 行的细节移入 `references/`。产物：SkillPackage。</step>

<assert>只引用真实存在的路径、工具和命令。</assert>
<assert>同一入参重复执行，产物结构保持一致。</assert>
<assert>参数确认表存在「待问」项且未获用户授权时，不产出技能文件。</assert>
<assert>标准级必须含 5 切面、生成策略理由与 tests/ 用例，缺一不交付。</assert>
</func>

<output>
## 输出格式

每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束、确认状态；过闸门、发生回退、交付前输出完整版。

generate/revise 交付固定四块，顺序不变：1 文件树（`SKILL.md`、`references/`、`tests/` + 职责）→ 2 `SKILL.md` 全文（frontmatter + 五段 + 级别附加段）→ 3 验收表（`contract.md` §5 每项 pass/fail + 四段证据 + 测试报告摘要，含待执行项）→ 4 使用与风险（加载方式、测试协议、未覆盖项）；review 交付评审报告。五段顺序固定：知识库 → 输入参数 → 背景约束 → 逻辑链条 → 输出格式。硬性规则：
- `class` 必须带 `level`（light|standard），一个技能只做一件事；`description` = 能力一句话 + 「当……时使用」 + 3–6 个触发词。
- 生成的技能必须在 `<inputs>` 写参数获取标准句、在 `<output>` 写仪表盘标准句（原文见 `references/tag-vocabulary.md`），且每步真的刷一次。
- standard 的 `<context>` 必须写 5 切面与生成策略（含理由）；`<note>` 必须引用 `tests/`；light 不强制。
- 交付前必须完成 `confirm-5`；无人工确认不得交付；交付后被拒退回 step 4/5。
- revise 交付变更摘要（改动文件、前后契约、回归结果、未覆盖项）；review 交付评审报告（问题、证据、严重级别、修复建议、风险、未覆盖项），且不改文件；upgrade 交付升级报告（结构/输入/流程冲突、证据、建议、diff、验证、版本）。
- 产物必须通过 `scripts/lint_skill.py`。
</output>

<checklist>
## 验收
**静态验收**
- [ ] `<class>` 带 `level`，且与任务复杂度匹配；五段齐全且顺序正确。
- [ ] `description` 含使用场景和 3–6 个触发词，且与 `mode` 入口对应。
- [ ] `mode` 分派一致：写skill/skill模板/任务框架化→generate，改skill→revise，评审skill→review，迭代升级→upgrade。
- [ ] 生成的技能在 `<inputs>` 写明参数获取与补充标准句，在 `<output>` 写明仪表盘标准句。
**行为验收**
- [ ] 6 个 step 切换都有 `confirm-N` 闸门；默认逐步停，batch 仅显式授权并记录。
- [ ] 迭代升级：≥3 轮或连续 revise≥2 次先询问用户；报告覆盖结构/输入/流程，不自动升级。
- [ ] 蓝图确认：`confirm-3` 前出示 target_level、框架、契约、切面、策略、证据、测试与预估行数。
- [ ] F1 框架节点可溯源、无孤点、未知项闭环；F2 契约含签名、步骤、分支、兜底。
- [ ] F3 切面与双核审计记录存在；F4 回归/压力覆盖达标。
- [ ] fail 已按结构/内容分流回退，未盲目重写。
- [ ] 每步尾部有仪表盘收口；gate/回退/交付前刷完整版，推导与假设有标注。
</checklist>

<guards>
## 守卫与反模式
| 反模式 | 替代做法 |
| --- | --- |
| 跳过 F1 直接写五段 | 先出任务框架，节点可溯源后再写函数 |
| 没有契约就织入 AOP | 先定签名、步骤、分支、兜底 |
| 自动推进，把沉默当确认 | 每步停下，只认明确放行词；无交互返回 blockers |
| 所有任务都造 standard | 先按 contract.md 判定，轻任务走 light |
| 一次抛出整张问卷 | 先 acquire，能推导的不问，只问不可推导项 |
| 跳过蓝图直接生成 | 每个 step 都要确认，蓝图确认不可省 |
| 校验失败就盲目重写 | 先判结构/内容 fail 类型，按分流表回退 |
| 用并行策略处理强顺序任务 | 按逻辑/发散度选单线、并行或混合 |
| 只写测试章节不落用例 | 标准级必须交付 tests/ 与评估协议 |
| 多轮后自动升级 | 先出升级建议卡，用户同意才跑 |
| 把用户改主意都当冲突 | 只记重复出现/影响行为的冲突 |

停止条件：见 `references/contract.md`——无人工确认、同一 step 被否决 2 次、三轮校验仍 fail、需要写技能目录外文件，均返回 blockers 或先征得确认。
</guards>
<note>
## 参考文件
- `references/framing.md` F1/F2；`references/aspects.md` F3；`references/testing.md` F4；`references/upgrade.md` 迭代升级。
- `references/contract.md`：级别判定、人工确认、蓝图、仪表盘、校验分流、验收标准与停止条件。
- `references/tag-vocabulary.md` 标准句；`references/examples.md` 可选样例；`templates/` 可选骨架；`scripts/lint_skill.py` 自检；`tests/` 回归样例。
- 能力索引：双核对抗 → `references/aspects.md` §双核对抗（step 4 执行）；压力测试 → `references/testing.md` §压力用例（step 5 执行）；内容结构化 → `references/framing.md` F1/F2 + `references/tag-vocabulary.md` 五段/标签。
- 自检：本包所有文档/模板/测试文件 ≤200 行（`scripts/lint_skill.py` 开发脚本除外），`SKILL.md` 亦须通过 lint；改动后跑 `tests/test_lint.py`、`tests/test_contract.py`、`tests/test_docs_consistency.py` 与 `tests/test_generator_smoke.py`。
</note>

</class>
