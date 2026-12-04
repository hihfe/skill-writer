# skill-writer

[![test](https://github.com/hihfe/skill-writer/actions/workflows/test.yml/badge.svg)](https://github.com/hihfe/skill-writer/actions/workflows/test.yml)

把任务编译成可调用、可验收的 OpenCode skill。

`skill-writer` 本身是一个 OpenCode skill：输入任务描述，输出结构化的 `SKILL.md`——包含入参契约、执行步骤、闸门和验收标准，并用内置 linter 做 0 fail 校验。

```text
f(subject, trigger, level, params, output_contract, constraints, evidence) -> SkillPackage
```

## 它能做什么

- 把一段流程固化成 `f(入参) -> 产物` 的可复用技能，而不是一段自由文本提示词。
- 按复杂度分流：轻任务用 `light`（≤120 行），重任务用 `standard`（≤200 行，含 gate / assert / checklist）。
- 参数不全时先追问，信息补齐后才开始生成，不硬编假设。
- 生成后跑 `scripts/lint_skill.py` 和 rubric，附验收表才算交付。

## 快速开始

OpenCode 会从项目级 `.opencode/skills/` 和全局 `~/.config/opencode/skills/` 发现技能。

全局安装：

```bash
git clone git@github.com:hihfe/skill-writer.git
cp -r skill-writer ~/.config/opencode/skills/skill-writer
```

或用脚本安装（默认全局，自动备份旧版本、剔除 `.git` 与缓存）：

```bash
./install.sh                      # ~/.config/opencode/skills/skill-writer
./install.sh /path/to/skills      # 自定义 skills 目录
```

项目级安装：

```bash
mkdir -p .opencode/skills
cp -r skill-writer .opencode/skills/skill-writer
```

安装后无需注册，重启会话即可被发现。

## 使用

自动触发：说「帮我写一个 XX skill」「把这个流程函数化」即可。

显式加载：`@skill-writer`，或让代理用 skill 工具按 ID `skill-writer` 加载。

一次典型调用：

1. 你给出任务和触发词；
2. 它整理参数现状（已有 / 可推导 / 待问），只问不可推导的项；
3. 给出级别建议和一页蓝图（standard 需你确认，light 展示后默认继续）；
4. 生成技能包，跑 lint + rubric，按四块交付：文件树、`SKILL.md` 全文、验收表、使用与风险。

## 工作原理

流程分六步：`acquire → reconcile → blueprint → generate → verify → deliver`。生成前必须过信息闸门，每步收口会输出进度仪表盘，校验失败按结构类 / 内容类分流回退。

完整的输入契约、五段结构、提问策略和仪表盘格式见 [HOW_IT_WORKS.md](HOW_IT_WORKS.md)。

## 目录结构

```text
skill-writer/
├── SKILL.md                      # 技能主体（standard 级）
├── HOW_IT_WORKS.md               # 设计说明：输入、结构、流程、校验
├── references/
│   ├── branches.md               # 级别判定、询问话术、蓝图、仪表盘
│   ├── tag-vocabulary.md         # 标签词典与标准句原文
│   ├── rubric.md                 # 验收标准
│   └── examples.md               # 反例、正例与完整调用
├── templates/                    # light / standard 两级骨架
├── scripts/lint_skill.py         # 结构校验器
└── tests/                        # 回归测试 + 正反例 fixture
```

## 校验与测试

```bash
python3 scripts/lint_skill.py path/to/SKILL.md
python3 scripts/lint_skill.py path/to/skill-dir --json
python3 -m unittest discover -s tests -q
```

`lint_skill.py` 检查级别声明、五段结构、标签嵌套、必填属性、步骤编号、参数重复、绝对路径与疑似密钥等；`tests/` 里每个 `bad-*` fixture 对应一种应被拦截的错误。

## License

MIT
