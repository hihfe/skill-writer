---
name: Bad Light Gate
description: 级别是 light 但带 gate 的测试技能。当测试 lint 时使用。触发词：测试、lint。
metadata:
  version: "1.0"
---

<class name="bad-light-gate" version="1.0" level="light">
<knowledge>
## 知识库

测试用。
</knowledge>
<inputs>
## 输入参数
<param name="x" type="string" required="true" rule="非空"/>
</inputs>
<context>
## 背景约束
- 测试。
</context>
<func name="run" inputs="x" returns="Text">
<step n="0" name="a">第一步。产物：a。</step>
<step n="1" name="b">第二步。产物：b。</step>
<gate name="done" back="step 0">不通过则回到 step 0。</gate>
</func>
<output>
## 输出格式
文本。
</output>
</class>
