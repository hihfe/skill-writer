# 执行契约与验收标准

降级：本文件不可用时，使用 `SKILL.md` `<context>` 的内联蓝图、标准句与 lint 口径，标注「降级模式：contract.md」。

## 1. 级别与信息

### 1.1 两级对照

| 维度 | light | standard |
| --- | --- | --- |
| 适用 | 一次性、探索性 | 常规开发、可重复 |
| 四段 | F1-lite + F2-lite | F1 → F2 → F3 → F4 |
| 步骤 | 1–2 | ≥3 |
| 取证 | 通常无需跨文件 | glob/grep/read + 证据表 |
| 控制流 | 无 gate/loop/assert | gate/loop/fallback/assert |
| AOP/测试 | 不写切面/不强制 tests | 5 切面+策略+tests |
| 体积 | ≤120 行 | ≤200 行 |
| 失败成本 | 低 | 高 |

### 1.2 判定

1. 产物：代码/测试/报告/配置→standard；说明/建议/清单→light。
2. I/O：固定 schema/模板→standard；开放→light。
3. 步骤：≥3 步/有中间产物→standard；1–2 步→light。
4. 证据：需跨文件核对/运行验证→standard；否则 light。

常规开发+固定 I/O+多步骤→standard，否则 light；不确定就问，不静默定级。
边界：进代码库/生产→standard；用户要快速草稿→light；切换级别说明原因。
升级/降级：出现跨文件证据/固定 schema/多步校验→升 standard；只需一次性说明→降 light。

### 1.3 信息闸门

七项：subject、trigger、mode、params、output_contract、constraints、target_level；upgrade 另读 upgrade_target。
四段：F1 节点可溯源/无孤点/未知项闭环；F2 签名/参数/步骤/分支/兜底齐；F3 5 切面+策略+审计；F4 回归/压力覆盖。
acquire 只收 subject 与已有信息；reconcile 推导并标依据；只问不可推导且影响行为项，每轮 1–3 问；用户拒绝且未授权→blockers。

## 2. 询问

`target_level` 缺失时给推荐：light（一次性/1–2 步）或 standard（常规/固定 I/O/需取证）。用户说「按推荐」则记 `assumption: target_level=...`。
触发歧义：「skill测试」未说明评审/补测试→先问清，不自动分派。

## 3. 调度细则

### 3.1 取证顺序

Serena → lsp → glob/grep/read；只引真实路径，记「路径 → 证明了什么」。

### 3.2 蓝图

字段：mode、target_level、框架、契约、切面、生成策略、证据计划、测试计划、预估行数、确认状态。

### 3.3 人工确认协议

粒度：run 的 step 0–5；`write_*` 在 step 4 一次确认；生成物不强制逐步确认。`confirm_policy=batch`（仅 generate+light）：仅限 confirm-0 显式「后续连续执行」授权；记录后 confirm-1..5 只出仪表盘，遇 blockers 停；默认 per-step；standard/revise/review/upgrade 不支持 batch。
迭代升级：同一会话 ≥3 轮或连续 revise ≥2 次，先询问用户；同意才跑 upgrade，不自动升级。

确认卡：`▶ [N/7] <step> · 产物 · 关键决策 · 下一步 · 确认/改/停`。

放行词：确认/继续/可以/OK/按此/通过；沉默、含糊、答非所问→重复询问，不推进。

拒绝：改→回本步修订，同一 step ≤2 次；超限→blockers。

无交互：停在第一个 confirm 闸门，返回 blockers，不假设同意。

交付：只在 confirm-5 后；被拒退回 step 4/5；人工/校验回退分开计数。

闸门序列：confirm-0 → confirm-1 → confirm-2 → confirm-3 → confirm-4 → confirm-5。

### 3.4 仪表盘

每步简版：步骤链、确认链、约束。过 gate/回退/交付前完整版：步骤、闸门、参数、四段、切面、中间产物、下一步。

示例：`✔0 ✔1 ■2 → 3 → 4 → 5 → 6`；确认链 `✔0 ✔1 待2 — — —`。仪表盘不进交付四块。

### 3.5 fail 分流

F1→step2；F2→step3；F3→step4；F4→step5；结构→step3；内容→step4；人工→对应 step。同点≤2、总≤3；超限 blockers。

### 3.6 停止

无确认/同一 step 被否 2 次/关键项矛盾/拒绝授权/三轮仍 fail/写目录外 → blockers 或先确认。

## 4. 验收标准

### 4.1 通用检查

| # | 检查项 | pass 判据 |
| --- | --- | --- |
| 1 | 级别 | class level 与复杂度一致；未定级已问 |
| 2 | 可发现性 | kebab-case；description 含能力/场景/3–6 触发词/mode |
| 3 | 五段 | 知识库/输入/背景/逻辑/输出齐全有序 |
| 4 | 知识库 | ≥3 记忆域、≥2 心智模型、边界 |
| 5 | 入参 | 每个 param 有 name/type/required/rule；选填有 default |
| 6 | 类与签名 | class name/version 与目录/frontmatter 一致；func 有 name/returns |
| 7 | 输出契约 | 路径/结构/格式可复核 |
| 8 | 标签 | 17 标签内、闭合、param 自闭合 |
| 9 | 安全 | 无绝对路径/密钥/个人目录 |
| 10 | 体积 | 单文件 ≤200 行；符合级别；长内容在 references；单一职责 |
| 11 | 参数补充 | 三列确认表；待问已清/授权；inputs 有标准句 |
| 12 | 蓝图 | 已确认；含 target_level/框架/契约/切面/策略/证据/测试/行数 |
| 13 | 仪表盘 | 每步收口；gate/回退/交付前完整版；output 有标准句 |
| 14 | 四段 | standard F1–F4 全；light F1-lite/F2-lite |
| 15 | 框架 | 节点可溯源/无孤点/未知项闭环 |
| 16 | 契约 | 签名/参数/步骤/分支/兜底；每步有输入/动作/产物/判据 |
| 17 | AOP | 5 切面；策略有理由；双核审计记录 |
| 18 | 测试 | generate/revise 回归+压力；review 用 lint+验收标准 |
| 19 | 人工确认 | 6 个 confirm 闸门；默认逐步停；batch 仅 generate+light 且显式授权；无交互 blockers |
| 20 | 过程证据 | 框架/契约/切面/测试四类可查 |
| 21 | 模式 | generate/revise/review/upgrade 映射唯一；review 只读；revise 先读 |
| 22 | 迭代升级 | ≥3 轮或连续 revise≥2 次先询问；报告覆盖结构/输入/流程；不自动升级 |

说明：19–20 仅 skill-writer 自身；review 不交付 skill 时 1–18 标 N/A，只验收 19–21 与评审报告。

### 4.2 分级检查

| 检查项 | light | standard |
| --- | --- | --- |
| 必需段 | 六段 | 五段+checklist+guards |
| 入参/函数 | ≥1 param/1 func | ≥1 param/≥1 func |
| 步骤 | 1–2 | ≥3 |
| 控制流 | 无 gate/loop/assert | ≥1 gate+≥1 assert；loop 配 fallback |
| AOP/测试 | 不写切面/不强制 tests | 5 切面+策略+tests/ |
| 信息/仪表盘 | 标准句+三行简版 | 标准句+完整版+蓝图/分流 |
| 附加段 | checklist/guards 可选 | checklist≥3+guards |
| 迭代升级 | 多轮后先询问用户 | 同左 |
| 正文 | ≤120 | ≤200 |

### 4.3 条件通过

外部命令不可用但写了替代方案；触发词重叠但写了优先级；证据仅口述且标来源；行为用例已写未执行（标「待执行」、协议、负责人，不写 pass）。

## 5. 反模式

| 反模式 | 修正 |
| --- | --- |
| 跳过 F1 直接写五段 | 先出框架并确认 |
| 没有契约就织入 AOP | 先定签名/步骤/分支/兜底 |
| 自动推进/沉默当确认 | 每步停，只认放行词 |
| 所有任务都造 standard | 先按 contract 判定 |
| 一次抛整张问卷 | 先 acquire，只问不可推导项 |
| 跳过蓝图直接生成 | 每个 step 确认 |
| 校验失败就盲目重写 | 先判结构/内容分流 |
| 用并行策略处理强顺序任务 | 按逻辑/发散度选策略 |
| 只写测试章节不落用例 | 标准级交付 tests/ |
| 把逐步确认套到生成物 | 生成物按需加检查点 |
| 只写「你是资深专家」 | 写记忆域/心智模型/边界 |
| light 塞 gate/loop | 删控制流或升 standard |
| 多轮后自动升级 | 先出建议卡，用户同意才跑 |
| 把用户改主意都当冲突 | 只记重复出现/影响行为的 |
