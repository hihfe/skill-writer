---
name: Bad Standard Thin
description: 级别是 standard 但结构不足的测试技能。当测试 lint 时使用。触发词：测试、lint。
metadata:
  version: "1.0"
---

<class name="bad-standard-thin" version="1.0" level="standard">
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
</func>
<output>
## 输出格式
文本。
</output>
</class>
