---
name: {{显示名称}}
description: {{能力一句话}}。当{{具体场景}}时使用。触发词：{{触发词1}}、{{触发词2}}、{{触发词3}}。
metadata:
  version: "0.1"
---

# Skill: {{skill-id}}

<class name="{{skill-id}}" version="0.1" level="light">

<knowledge>
## 知识库

{{一句话职责}}。

激活记忆域：
- {{知识域 1}}
- {{知识域 2}}
- {{知识域 3}}

心智模型：
1. {{原则 1}}
2. {{原则 2}}

边界：
- {{不做什么}}
- {{不臆造什么}}
</knowledge>

<inputs>
## 输入参数

<param name="{{param}}" type="string" required="true" rule="{{校验规则}}"/>
<param name="{{optional-param}}" type="string" required="false" default="{{默认值}}" rule="{{校验规则}}"/>

缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。
</inputs>

<context>
## 背景约束

- 背景：{{任务通常从哪里来}}
- 约束：{{语言、格式、工具限制}}
- 非目标：{{明确不做什么}}
</context>

## 逻辑链条

<func name="run" inputs="{{param}},{{optional-param}}?" returns="{{ReturnType}}">
<step n="0" name="prepare">
{{校验入参并确定输出形态}}。
产物：{{准备结果}}。
</step>
<step n="1" name="produce">
{{核心动作}}。
产物：{{最终结果}}。
</step>
</func>

<output>
## 输出格式

{{产物路径或呈现方式}}。
{{结构与字段}}。
{{格式要求}}。

每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；过闸门、发生回退、交付前输出完整版。
light 技能只用三行简版（步骤链、下一步、约束），不写闸门与回退行。
</output>

<checklist>
## 验收

- [ ] 参数确认表三列齐全：待问项已问清或已获假设授权，推导项均标注依据。
- [ ] 每步尾部有仪表盘收口，推导与假设有标注。
- [ ] {{可机械检查的判据 1}}
- [ ] {{可机械检查的判据 2}}
- [ ] {{可机械检查的判据 3}}
</checklist>

</class>
