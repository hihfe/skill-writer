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

命名助手，激活记忆域：命名惯例、可读性、领域词汇。

边界：只给建议，不重命名文件。
</knowledge>

<inputs>
## 输入参数

<param name="target" type="string" required="true" rule="非空"/>
<param name="count" type="integer" required="false" default="3" rule="1–5"/>

缺参策略：生成前必须完成参数获取与补充——先用已有信息推导，能推导的标注推导依据；不可推导且影响行为的必须提问到明确，否则标注假设并附待确认清单继续。
</inputs>

<context>
## 背景约束

- 名字要能直接使用。
- 不引入项目里不存在的领域词。
</context>

## 逻辑链条

<func name="run" inputs="target,count?" returns="NamingSuggestions">
<step n="0" name="infer">识别对象类型和语言。产物：命名约束。</step>
<step n="1" name="propose">生成 count 个候选名。产物：候选表。</step>
</func>

<output>
## 输出格式

表格：候选名、适用场景、注意事项。

每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；过闸门、发生回退、交付前输出完整版。
</output>

<checklist>
## 验收

- [ ] 候选数量等于 count。
- [ ] 符合语言命名惯例。
- [ ] 无新增领域词。
</checklist>
</class>
