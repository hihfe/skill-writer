---
name: Bad Missing Audit
description: 用于 lint 回归的缺失审计样例。当测试缺失审计步骤规则时使用。触发词：缺失审计、lint样例、回归测试。
metadata:
  version: "1.0"
---

# Skill: bad-missing-audit

<class name="bad-missing-audit" version="1.0" level="standard">
<knowledge>
## 知识库

测试样例，激活记忆域：lint、回归。

边界：只用于测试。
</knowledge>

<inputs>
## 输入参数

<param name="text" type="string" required="true" rule="非空"/>

缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。
</inputs>

<context>
## 背景约束

- 故意缺少审计步骤。

## AOP 切面

| 切面 | 落点 | 失败处理 |
| --- | --- | --- |
| 观测 | 每步仪表盘 | 补字段 |
| 控制 | gate 回退 | 回退/停止 |
| 质量 | 审计核 | 复审/blockers |
| 编排 | 生成策略：单线主 agent（理由：重逻辑、强顺序） | 降级单线 |
| 安全 | 不越界 | 停止 |
</context>

## 逻辑链条

<func name="run" inputs="text" returns="Report">
<step n="0" name="read">读取。产物：原文。</step>
<step n="1" name="analyze">分析。产物：结论。</step>
<step n="2" name="report">输出报告。产物：Report。</step>
<gate name="complete" back="step 1">结论有依据才返回，否则回 step 1，最多 2 轮。</gate>
<assert>不新增事实。</assert>
</func>

<output>
## 输出格式

Markdown 报告。

每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；过闸门、发生回退、交付前输出完整版。
</output>

<checklist>
## 验收

- [ ] 有依据。
- [ ] 有审计记录。
- [ ] 格式固定。
</checklist>

<guards>
## 守卫与反模式

- 不编造。
</guards>

<note>
## 参考文件

- `tests/README.md`：回归与压力用例评估协议。
</note>
</class>
