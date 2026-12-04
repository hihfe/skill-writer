# skill-writer

把任务编译成可调用、可验收的 OpenCode skill。

`skill-writer` 是一个 OpenCode skill：输入一段任务描述，它会先和你对齐参数、判定复杂度级别（light / standard），再产出一个结构化的 `SKILL.md`，并用内置 linter 做 0 fail 校验。

## 它解决什么问题

- **写得散**：把流程固化成 `f(入参) -> 产物` 的五段结构（知识库 / 输入参数 / 背景约束 / 逻辑链条 / 输出格式）。
- **写得太重**：按复杂度分流，轻任务走 light（≤120 行），重任务走 standard（≤200 行，含 gate / assert / checklist / guards）。
- **写了不可验收**：自带 `scripts/lint_skill.py` 和 rubric，产物必须过检查才算交付。

## 安装

OpenCode 会从项目级 `.opencode/skills/` 和全局 `~/.config/opencode/skills/` 发现技能。

全局安装（所有项目可用）：

```bash
git clone git@github.com:hihfe/skill-writer.git
cp -r skill-writer ~/.config/opencode/skills/skill-writer
```

或用脚本安装到指定目录：

```bash
./install.sh                      # 默认装到 ~/.config/opencode/skills/skill-writer
./install.sh /path/to/skills      # 装到自定义 skills 目录
```

项目级安装：

```bash
mkdir -p .opencode/skills
cp -r skill-writer .opencode/skills/skill-writer
```

安装后无需注册，重启会话即可被发现。

## 使用

自动触发：描述「帮我写一个 XX skill」「把这个流程函数化」即可。

显式加载：

```text
@skill-writer
```

或让代理用 skill 工具按 ID `skill-writer` 加载。

一次典型交互：

1. 你给出任务和触发词；
2. 它给出级别建议与一页蓝图（standard 需你确认，light 展示后默认继续）；
3. 你确认后生成技能包；
4. 它跑 lint 并附验收表，最后按四块交付（文件树 / SKILL.md 全文 / 验收表 / 使用与风险）。

## 目录结构

```text
skill-writer/
├── SKILL.md                      # 技能主体（standard 级）
├── references/
│   ├── branches.md               # 级别判定、询问话术、取证顺序、蓝图、仪表盘、停止条件
│   ├── tag-vocabulary.md         # 标签词典与标准句原文
│   ├── rubric.md                 # 验收标准
│   └── examples.md               # 反例、正例与完整调用
├── templates/
│   ├── SKILL.light.template.md
│   └── SKILL.standard.template.md
├── scripts/
│   └── lint_skill.py             # 结构校验器
└── tests/
    ├── test_lint.py              # 回归测试
    └── fixtures/                 # 正例与各类反例
```

## 校验与测试

```bash
python3 scripts/lint_skill.py path/to/SKILL.md
python3 scripts/lint_skill.py path/to/skill-dir --json
python3 -m unittest discover -s tests -q
```

`lint_skill.py` 检查级别声明、五段结构、标签嵌套、必填属性、步骤编号、参数重复等；`tests/` 里每个 `bad-*` fixture 对应一种应被拦截的错误。

## License

MIT
