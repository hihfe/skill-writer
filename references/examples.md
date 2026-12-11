# 反例、正例与完整调用

以下示例聚焦结构；完整验收以 `contract.md` 为准。

## 反例：不可执行

`description` 无触发词；无 `<class>`/`level`/五段/`param`/`step`/`gate`；只有人设和“仔细思考”。
问题：不可发现、不可调用、不可验收。

## 正例一：light（起名）

```markdown
<class name="naming-helper" version="1.0" level="light">
<knowledge>命名助手；记忆域：命名惯例/可读性/领域词汇；心智模型：上下文优先、短名优于解释；边界：只建议不改文件。</knowledge>
<inputs>
<param name="target" type="string" required="true" rule="非空"/>
<param name="count" type="integer" required="false" default="3" rule="1–5"/>
缺参策略：生成前必须完成参数获取与补充——先推导、再提问、否则假设。
</inputs>
<context>- 名字可直接用；不引入不存在的领域词。</context>
<func name="run" inputs="target,count?" returns="NamingSuggestions">
<step n="0">识别对象/语言。产物：约束。</step>
<step n="1">生成 count 个候选。产物：候选表。</step>
</func>
<output>表格：候选名/场景/注意；每步收口输出仪表盘。</output>
<checklist>
- [ ] 数量=count。
- [ ] 符合语言惯例。
- [ ] 无新增领域词。
</checklist>
</class>
```

特点：1 个函数、2 个步骤，无 gate/AOP/tests。

## 正例二：standard（会议纪要）

```markdown
<class name="meeting-minutes" version="1.1" level="standard">
<knowledge>会议整理器；记忆域：会议/压缩/行动项；心智模型：先分结论/待办/分歧、行动项必须有负责人和时间；边界：不补写。</knowledge>
<inputs>
<param name="raw_notes" type="string | path" required="true" rule="非空"/>
<param name="meeting_date" type="string" required="false" default="从记录推断" rule="YYYY-MM-DD"/>
缺参策略：生成前必须完成参数获取与补充——先推导、再提问、否则假设。
</inputs>
<context>
- 记录可能有错字；不把讨论写进结论。
## AOP 切面
| 切面 | 落点 | 失败处理 |
| --- | --- | --- |
| 观测 | 每步仪表盘 | 补字段 |
| 控制 | completeness gate | 回退 |
| 质量 | 审计核 | 复审 |
| 编排 | 生成策略：单线主 agent（重逻辑） | 降级 |
| 安全 | 不补写 | 停止 |
</context>
<func name="run" inputs="raw_notes,meeting_date?" returns="Minutes">
<step n="0">读取。产物：原文索引。</step>
<step n="1">分类结论/行动/分歧。产物：分类表。</step>
<step n="2">压缩+补负责人/截止。产物：纪要草稿。</step>
<step n="3" name="audit">审计核回查原文。产物：审计记录。</step>
<gate name="completeness" back="step 1">结论可定位、行动有负责人或待确认，否则回 step 1，≤2 轮。</gate>
<assert>不新增原文没有的事实。</assert>
</func>
<output>四节：会议信息/结论/行动项表/待确认；每步收口输出仪表盘。</output>
<checklist>
- [ ] 结论可定位。
- [ ] 行动项完整或待确认。
- [ ] 无新增事实。
- [ ] AOP 与 tests 齐全。
</checklist>
<guards>不替缺席者分配；记录短则说信息不足。</guards>
<note>tests/README.md：回归/压力协议。</note>
</class>
```

特点：4 个步骤、gate/assert/checklist/guards、AOP、tests 引用。

## 一次完整调用：写代码审查 skill

1. **acquire**：收 `subject`；可推导 `trigger`、`mode=generate`、`target_level=standard`；待问 `params`、`output_contract`。输出确认卡。
2. **reconcile**：glob/grep 确认无同名 skill；问清审查对象与输出路径；用户确认。
3. **frame**：目标=审查报告；约束=只审 diff/不改代码；概念=变更/风险/建议；未知项闭环。确认。
4. **contentize**：`run(diff, language?) -> ReviewReport`，步骤 `collect → analyze → audit → report`，gate `complete` 回 step 1，出蓝图。确认。
5. **weave**：重逻辑→单线主 agent；列 5 切面；审计核复核；`write_standard` 落盘。确认。
6. **test**：生成 `tests/cases/regression.yaml`、`stress.yaml`、`README.md`；跑 lint + 验收标准 + 静态检查；行为用例未跑标「待执行」。确认。
7. **deliver**：文件树、`SKILL.md` 全文、验收表、使用与风险。交付后要改退回 step 4/5。

每步都停，`confirm-0` 到 `confirm-5` 缺一不可。

## 模式入口

| 触发 | mode | 差异 |
| --- | --- | --- |
| 写skill / skill模板 / 任务框架化 | generate | 全流程，落盘新技能与 tests/ |
| 改skill / 补测试 / 加用例 | revise | 先读现有文件，增量修改，交付变更摘要 |
| 评审skill | review | 只读不写，交付评审报告 |
| 迭代升级 | upgrade | ≥3 轮先询问；报告覆盖结构/输入/流程 |

只说「skill测试」且未说明评审/补测试→先问清，不自动分派。

迭代升级示例：

```text
⚠ [迭代升级建议] 本会话已 4 轮 / 连续 revise 2 次
检测到：结构上 AOP 只写名词；输入上反复补 params；流程上用户两次要求跳过确认。
是否升级？1 升级 / 2 只修当前问题 / 3 暂不升级
```

用户选 1 后，出升级报告（结构/输入/流程冲突 + 证据 + 建议），确认后才改文件。

## 逐步确认

```text
▶ [2/7] frame 完成 · 待人工确认
产物：任务框架图（5 节点 / 3 条边 / 2 个未知项）
下一步：contentize
回复「确认」继续；「改：<意见>」退回本步；「停」终止。
```

用户回「改：把语言也作为约束」→ 修订后重新出示，同一 step 最多 2 次。无交互时停在第一个确认闸门并返回 blockers，不假设同意。

## 常见误用

| 误用 | 修正 |
| --- | --- |
| 所有任务都造 standard | 先按 contract.md 判定 |
| 信息不全就先写一版 | 先 acquire → reconcile |
| 一次抛出整张问卷 | 每轮只问 1–3 个不可推导项 |
| 跳过 F1 直接写五段 | 先出任务框架并确认 |
| 跳过蓝图直接生成 | 每个 step 都要确认 |
| 自动推进/沉默当确认 | 每步停，只认放行词 |
| 校验失败就盲目重写 | 先判结构/内容分流 |
| light 里塞 gate/loop | 删控制流或升 standard |
