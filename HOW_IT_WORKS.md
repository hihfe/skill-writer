# 工作原理

本文说明 `skill-writer` 的设计模型、输入输出契约和执行流程。快速安装与使用见 [README.md](README.md)。

## 模型：技能是纯函数

`skill-writer` 把一个任务编译成技能包，核心签名是：

```text
f(subject, trigger, level, params, output_contract, constraints, evidence) -> SkillPackage
```

三个直接推论：

- **输出由入参和取证结果决定**。同样的输入重复执行，产物结构保持一致。
- **证据先于结论**。引用任何路径、工具或命令前先确认它存在；证据不足就回退取证，不补想象。
- **信息不足不硬编**。能推导的标注依据，不能推导且影响行为的先问清楚，否则不生成。

生成物是一个 `SKILL.md`，用一套可解析标签描述签名和逻辑：标签负责结构，Markdown 标题负责阅读，linter 靠标签做静态校验。

## 输入

| 参数 | 要什么 | 缺失时 |
| --- | --- | --- |
| `subject` | 一句话说清要沉淀的任务，无歧义 | 必问，最小必答集 |
| `trigger` | 3–6 个具体触发词，不与现有技能重叠 | 可从 subject 推导，标依据 |
| `level` | `light` / `standard` | 给推荐 + 理由，问用户 |
| `params` | 名称、类型、必填、默认、校验规则 | 可从任务产物推导 |
| `output_contract` | 产物路径、结构、格式，可复核 | 可从任务类型推导 |
| `constraints` | 工具、权限、token 预算 | 默认无限制，标假设 |
| `evidence` | 真实存在的文件或命令输出 | 可选，standard 需取证 |

前六项是生成前必须对齐的契约；`evidence` 是标准分支的取证输入。

生成的技能还会在 `<inputs>` 中写入一条固定的缺参策略：

```text
缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。
```

## 输出：五段结构

生成的 `SKILL.md` 固定五段，顺序不变：

| 五段 | 职责 | 写什么 |
| --- | --- | --- |
| 知识库 | 知识模型 | 激活记忆域、心智模型、能力边界；不写“你是资深专家”这类空话 |
| 输入参数 | 契约 | `param` 的名称/类型/必填/默认/校验，外加缺参策略标准句 |
| 背景约束 | 背景与边界 | 任务背景、非目标、依赖、权限、工具与 token 预算 |
| 逻辑链条 | 流程 | `func` + `step`；standard 另加 `gate` / `assert` / 回退 |
| 输出格式 | 交付契约 | 路径、结构、格式，外加仪表盘标准句 |

正文只允许以下 17 个标签：

| 标签 | 作用 | 次数 |
| --- | --- | --- |
| `<class>` | 根节点，带 `name` / `version` / `level` | 1 |
| `<knowledge>` | 知识库 | 1 |
| `<inputs>` + `<param>` | 入参契约 | 1 / ≥1 |
| `<context>` | 背景约束 | 1 |
| `<func>` + `<step>` | 流程与中间产物 | ≥1 / 见级别 |
| `<gate>` | 闸门：通过判据与回退目标 | standard ≥1 |
| `<loop>` / `<fallback>` | 有界循环 / 失败返回 | 0–2 |
| `<call>` | 调用其他函数或脚本 | 0–N |
| `<assert>` | 必须成立的不变量 | standard ≥1 |
| `<output>` | 输出契约 | 1 |
| `<checklist>` / `<guards>` | 验收项 / 反模式与停止条件 | standard 必填 |
| `<example>` / `<note>` | 示例 / 参考文件 | 0–3 / 0–2 |

硬边界：只产出技能包，不执行业务；不写技能目录之外的文件；不臆造路径、工具、命令。

## 信息不足时

生成前必须先过信息闸门：把输入分成三列，三列都填满才允许动笔。

| 已有 | 可推导 | 待问 |
| --- | --- | --- |
| 用户明确给出的 | 能从上下文、现有技能、`AGENTS.md`、目录结构推出的，必须标“依据” | 推导不出、且会改变技能行为的 |

获取顺序是 `acquire → reconcile → 提问`：

1. **acquire**：只收用户已给信息和最小必答集 `subject`，不甩整张问卷。
2. **reconcile**：推导能推导的，逐项记录依据；与现有技能、配置冲突时直接指出。
3. **只问剩下的**：每轮合并 1–3 个不可推导的问题，问到“待问”列清空为止，不设问数上限。

其他规则：

- 推导必须写依据，可被用户复核；推错了会在蓝图阶段被否决。
- 用户说“按推荐 / 先这样 / 直接生成”才可带假设继续，并在交付中列出待确认项。
- 用户拒绝继续回答且未授权假设时，返回 blockers 和参数确认表，不生成半成品。
- 需要写技能目录之外的文件时，先征得确认。

对话示例：

```text
用户：帮我把「提交前自查」做成 skill。

skill-writer：
参数现状
  已有    subject=提交前自查
  可推导  trigger（从 subject 与现有技能名推导）· constraints（无特殊限制）
  待问    level · params · output_contract

先确认两点：
1. 级别：standard（推荐）——常规开发流程、输入输出固定、需要跨文件取证；
   light 则只做一次性清单。
2. 自查覆盖哪些检查项？产物是清单、报告还是阻断式脚本？

回复「按推荐」即采用推荐级别。
```

## 执行流程

```mermaid
flowchart TD
    A["输入：subject + 已知信息"] --> B["acquire：已有 / 可推导 / 待问"]
    B --> C{"三列填满？"}
    C -- 否 --> D["每轮问 1–3 个不可推导项"]
    D --> B
    C -- 是 --> E["blueprint：级别 + 五段骨架 + gate"]
    E --> F{"standard 已确认？"}
    F -- 否 / 要改 --> B
    F -- 是 / light --> G["generate：按模板落盘"]
    G --> H["verify：lint + rubric"]
    H --> I{"0 fail？"}
    I -- 否 --> J["按 fail 类型：结构类回蓝图 / 内容类回生成"]
    J --> E
    J --> G
    I -- 是 --> K["deliver：文件树 / SKILL.md / 验收表 / 使用与风险"]
```

| 步骤 | 做什么 | 产物 |
| --- | --- | --- |
| 0 acquire | 收集已给信息，列参数现状 | 参数现状表 |
| 1 reconcile | 验证自洽、推导可推导项、提问 | 参数确认表 |
| 2 blueprint | 级别 + 五段骨架 + 控制流 + 证据计划 + 预估行数 | 蓝图 + 确认记录 |
| 3 generate | 按级别分派模板生成 | SkillPackage 草稿 |
| 4 verify | 跑 lint 与 rubric，判定 fail 类型 | 验收表 |
| 5 deliver | 按四块交付 | 交付包 |

三个闸门：

- **reconcile-gate**：仍有“待问”且未获授权，或有未推导项 → 回 step 1；三列填满才进 step 2。
- **blueprint-gate**：standard 必须等用户“确认 / 按蓝图”（说“直接生成”可跳过）；light 展示后默认继续。被否决则回 step 1 重出蓝图。
- **verify-gate**：0 fail 才进 deliver；结构类 fail 回 step 2，内容类回 step 3，同一回退点 ≤2 次、总轮次 ≤3，超限返回 blockers。

蓝图是一页纸，必须包含：级别与理由、五段骨架、`func/step/gate` 结构、param 来源（已确认 / 推导+依据 / 待问 / 假设）、证据计划、预估行数。

## 进度仪表盘

仪表盘是对话内的过程存证，不是交付内容，不进入最后四块交付。每个 step 收口输出简版；过闸门、发生回退、交付前输出完整版。

简版（每步尾部）：

**▶ [3/6] generate 收口 · 下一步 verify · 回退 0/3**

```text
步骤  ✔0 ✔1 ✔2 ■3 → 4 → 5
约束  正文≤200行 · lint 0 fail · 只用相对路径
```

完整版（过 gate / 回退 / deliver 前）：

**⚙ skill-writer · standard · run [3/6] generate · 回退 结构0/2 内容0/2 总0/3**

```text
步骤     ✔0 acquire → ✔1 reconcile → ✔2 blueprint → ■3 generate → 4 verify → 5 deliver
闸门     reconcile-gate ✔(三列填满) · blueprint-gate ✔(用户「确认」) · verify-gate 待判
参数     subject ✔ │ trigger 推导+依据 │ params ✔ │ output_contract ✔ │ constraints 假设(无限制) │ level 推导 standard
约束     正文≤200行 · lint 0 fail · 相对路径 · 一次一个技能包
中间产物 参数确认表 ✔ → 蓝图 ✔ → 草稿 生成中 → 验收表 —
下一步   落盘后跑 lint + rubric，记录 fail 类型
```

要点：步骤链用 `✔`（完成）/ `■`（当前）/ 数字（未到）标注；参数栏区分“已确认 / 推导+依据 / 假设”，推导错误当场可见；回退计数超限即返回 blockers，不会无限重写。

## 级别选择

级别只由复杂度决定，与任务重要性无关。

| 维度 | light | standard |
| --- | --- | --- |
| 适用 | 一次性、探索性、输出不固定 | 常规开发、输入输出固定、可重复执行 |
| 步骤 | 1–2 步 | ≥3 步 |
| 取证 | 通常不需要 | 必须 glob/grep/read 并记录路径 |
| 控制流 | 禁止 gate / loop / assert | ≥1 个 gate，loop 必配 fallback，≥1 个 assert |
| 附加段 | checklist / guards 可选 | checklist / guards 必填 |
| 体积 | ≤120 行 | ≤200 行 |
| 典型产物 | 说明、建议、清单、短文 | 代码、测试、审查报告、配置 |

判定规则：**常规开发 + 固定输入输出 + 多步骤**，三条同时成立 → `standard`；否则 → `light`。拿不准就推荐并询问，不静默选择。切换级别必须说明原因。

## 验收与交付

`scripts/lint_skill.py` 做静态检查：frontmatter、级别声明、五段结构、标签闭合与嵌套、必填属性、步骤编号、参数重复、路径与疑似密钥等。要求 0 fail。

rubric 在 lint 之外检查可发现性、参数完整性、证据、触发词冲突、契约可复核等。fail 先判类型再回退：

| fail 类型 | 判据 | 回退点 |
| --- | --- | --- |
| 结构类 | 五段缺失或顺序错、step 数 / gate back 不合规、标签未闭合、行数超限、标准句缺失、checklist / assert 不足 | step 2 重出蓝图 |
| 内容类 | 路径或工具臆造、证据缺口、触发词重叠、契约不可复核、步骤无产物 | step 3 重新生成 |

交付固定四块，顺序不变：

1. 文件树（新增 / 修改文件 + 职责）
2. `SKILL.md` 全文
3. 验收表（rubric 每项 pass / fail + 证据，注明级别）
4. 使用与风险（加载方式、最小测试命令、未覆盖项）

## 完整示例

用户输入：

```text
帮我把「给变量起名」做成 skill，触发词：起名、重命名、命名建议。
```

生成结果（节选，省略 `context` 与 `checklist`，完整版见 `tests/fixtures/naming-helper/SKILL.md`）：

```markdown
---
name: Naming Helper
description: 给变量、函数或文件起符合语境的名字。当用户要求起名、重命名或对比命名方案时使用。触发词：起名、重命名、命名建议、变量命名。
metadata:
  version: "1.0"
---

<class name="naming-helper" version="1.0" level="light">
<knowledge>
## 知识库
命名助手，激活记忆域：命名惯例、可读性、领域词汇。
边界：只给建议，不重命名文件。
</knowledge>

<inputs>
## 输入参数
<param name="target" type="string" required="true" rule="非空"/>
<param name="count" type="integer" required="false" default="3" rule="1–5"/>
</inputs>

<func name="run" inputs="target,count?" returns="NamingSuggestions">
<step n="0" name="infer">识别对象类型和语言。产物：命名约束。</step>
<step n="1" name="propose">生成 count 个候选名。产物：候选表。</step>
</func>

<output>
## 输出格式
表格：候选名、适用场景、注意事项。
</output>
</class>
```

## 参考文件

| 文件 | 内容 |
| --- | --- |
| `references/branches.md` | 级别判定、信息充分性、询问话术、取证顺序、蓝图、仪表盘、校验分流、停止条件 |
| `references/tag-vocabulary.md` | 17 个标签的词典、五段映射、标准句原文 |
| `references/rubric.md` | 验收标准与验收表格式 |
| `references/examples.md` | 反例、正例与一次完整调用 |
| `templates/` | light / standard 两级骨架 |
| `scripts/lint_skill.py` | 结构校验器 |
| `tests/` | 回归测试与正反例 fixture |
