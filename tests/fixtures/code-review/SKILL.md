---
name: Code Review
description: 审查代码变更并输出风险和修改建议。当用户要求代码审查、review 或检查 diff 时使用。触发词：代码审查、review、diff 检查、风险点。
metadata:
  version: "1.0"
---

# Skill: code-review

<class name="code-review" version="1.0" level="standard">
<knowledge>
## 知识库

代码审查器，激活记忆域：代码审查、风险分级、测试覆盖。

边界：不直接改代码，只输出审查报告。
</knowledge>

<inputs>
## 输入参数

<param name="diff" type="string | path" required="true" rule="非空"/>
<param name="language" type="string" required="false" default="从代码推断" rule="语言名"/>

缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。
</inputs>

<context>
## 背景约束

- 只审查变更范围。
- 不提出与本次 diff 无关的重构。

## AOP 切面

| 切面 | 落点 | 失败处理 |
| --- | --- | --- |
| 观测 | 每步仪表盘 | 补字段 |
| 控制 | complete gate 回退 | 回退/停止 |
| 质量 | 审计核 | 复审/blockers |
| 编排 | 生成策略：单线主 agent（理由：重逻辑、强顺序、可验证） | 降级单线 |
| 安全 | 只审查 diff | 停止 |

## 迭代升级

- 同一会话 ≥3 轮或连续 revise ≥2 次，先询问用户；按结构/输入/流程对齐。
</context>

## 逻辑链条

<func name="run" inputs="diff,language?" returns="ReviewReport">
<step n="0" name="collect">读取 diff 和相关文件。产物：变更清单。</step>
<step n="1" name="analyze">按正确性、安全、性能、可维护性分类。产物：风险列表。</step>
<step n="2" name="report">按严重级别排序并给出修改建议。产物：ReviewReport。</step>
<step n="3" name="audit">审计核复核风险列表：证据缺口、矛盾、越界。产物：审计记录。</step>
<gate name="complete" back="step 1">每条风险都有文件位置和理由才返回，否则回到 step 1，最多 2 轮。</gate>
<assert>不评论 diff 之外的代码。</assert>
<assert>关键产物经审计核复核。</assert>
</func>

<output>
## 输出格式

Markdown：结论、风险表、建议修改、未覆盖项。

每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；过闸门、发生回退、交付前输出完整版。
</output>

<checklist>
## 验收

- [ ] 每条风险有文件位置。
- [ ] 风险按严重级别排序。
- [ ] 未覆盖项已列出。
</checklist>

<guards>
## 守卫与反模式

- 不做与 diff 无关的评论。
- diff 为空时返回信息不足。
</guards>

<note>
## 参考文件

- `tests/README.md`：回归与压力用例评估协议。
</note>
</class>
