---
name: {{显示名称}}
description: {{能力一句话}}。当{{具体场景}}时使用。触发词：{{触发词1}}、{{触发词2}}、{{触发词3}}。
metadata:
  version: "0.1"
---

# Skill: {{skill-id}}

<class name="{{skill-id}}" version="0.1" level="standard">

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
- 依赖：{{需要读取的文件或命令}}
</context>

## 逻辑链条

<func name="run" inputs="{{param}},{{optional-param}}?" returns="{{ReturnType}}">
<step n="0" name="collect">
{{取证：读取哪些文件或运行哪些只读命令}}。
产物：{{证据表}}。
</step>
<step n="1" name="plan">
{{根据证据确定处理方案}}。
产物：{{方案或分类结果}}。
</step>
<step n="2" name="produce">
{{核心动作}}。
产物：{{最终结果}}。
</step>
<step n="3" name="verify">
按验收标准逐条核对。
产物：{{验收表}}。
</step>
<gate name="{{gate-name}}" back="step 1">
{{可判定的通过条件}}。不通过则回到 step {{n}}，最多 {{N}} 轮；超限返回 blockers。
</gate>
<assert>{{必须成立的不变量}}</assert>
</func>

<output>
## 输出格式

{{产物路径}}。
{{结构与字段}}。
{{格式要求}}。

每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；过闸门、发生回退、交付前输出完整版。
完整版含闸门、参数三列、中间产物、回退计数；不进交付产物，交付前刷一次作存证。
</output>

<checklist>
## 验收

- [ ] 参数确认表三列齐全：待问项已问清或已获假设授权，推导项均标注依据。
- [ ] 每步尾部有仪表盘收口，gate/回退/交付前刷了完整版。
- [ ] {{可机械检查的判据 1}}
- [ ] {{可机械检查的判据 2}}
- [ ] {{可机械检查的判据 3}}
</checklist>

<guards>
## 守卫与反模式

- 不做：{{...}}
- 停止条件：{{...}}
</guards>

<note>
## 参考文件

- `{{references/...}}`：{{用途}}
</note>

</class>
