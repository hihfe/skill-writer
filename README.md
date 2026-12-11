# skill-writer

[![test](https://github.com/hihfe/skill-writer/actions/workflows/test.yml/badge.svg)](https://github.com/hihfe/skill-writer/actions/workflows/test.yml)

把零散任务编译成可调用、可验收的 OpenCode skill。

`skill-writer` 本身是一个 OpenCode skill：输入任务描述，输出结构化 `SKILL.md`——包含入参契约、执行步骤、闸门、AOP 切面、审计与测试，并用内置 linter 做 0 fail 校验。

```text
f(subject, trigger, target_level, mode, confirm_policy, params,
  output_contract, constraints, evidence) -> SkillPackage | ReviewReport
```

## 它能做什么

- **四段流水线**：F1 任务框架化 → F2 函数契约 → F3 内容框架化（AOP）→ F4 测试框架。
- **四种入口**：`generate` 新建、`revise` 增量修改、`review` 只读评审、`upgrade` 迭代升级；触发词唯一映射。
- **迭代升级**：同一会话 ≥3 轮或连续 revise ≥2 次，先询问用户；报告覆盖结构/输入/流程。
- **逐步确认**：run 的 step 0–5 每次切换都停；`confirm_policy=batch` 仅限 generate+light 且显式授权。
- **AOP 五切面**：观测（仪表盘）、控制（步进）、质量（双核）、编排（生成策略）、安全（边界）。
- **双核对抗**：生成核产出，审计核找证据缺口/矛盾/越界；默认单 agent 角色切换。
- **测试框架**：标准级交付回归/压力用例与评估协议；light 可选 checklist。
- **自检**：lint + 单元测试 + 行为冒烟协议；文档/模板/测试文件均 ≤200 行。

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

| 触发词 | mode | 行为 |
| --- | --- | --- |
| 写skill / skill模板 / 任务框架化 | generate | 新建技能，落盘 `SKILL.md` + `tests/` |
| 改skill / 补测试 / 加用例 | revise | 先读现有文件，增量修改 |
| 评审skill | review | 只读评审，不改文件 |
| 迭代升级 | upgrade | 多轮后先询问；报告覆盖结构/输入/流程 |

只说「skill测试」且未说明评审/补测试时，会先问清，不自动分派。

一次典型调用：

1. 你给出任务和触发词；
2. 整理参数现状（已有 / 可推导 / 待问），只问不可推导项；
3. F1 出任务框架，F2 出函数契约与蓝图，逐步确认；
4. F3 选生成策略，列 5 切面，生成核 + 审计核复核；
5. F4 生成回归/压力用例，跑 lint + 验收标准 + 静态检查；
6. 交付文件树、`SKILL.md`、验收表、使用与风险。

默认每一步都要你确认；`generate + light` 可显式授权 batch，之后只出仪表盘。

## 目录结构

```text
skill-writer/
├── SKILL.md                      # 技能主体（standard 级，≤200 行）
├── CHANGELOG.md                  # 版本变更
├── references/
│   ├── framing.md                # F1/F2 任务框架与函数契约
│   ├── aspects.md                # F3 5 切面、双核、生成策略
│   ├── testing.md                # F4 回归/压力用例与协议
│   ├── upgrade.md                # 迭代升级：触发、冲突分析、报告
│   ├── contract.md               # 级别、确认、仪表盘、验收、反模式
│   ├── tag-vocabulary.md         # 17 个标签与标准句
│   └── examples.md               # 正反例与完整调用
├── templates/                    # light / standard 骨架
├── scripts/lint_skill.py         # 结构校验器
└── tests/                        # 单元测试、fixture、行为冒烟用例
```

## 校验与测试

```bash
python3 scripts/lint_skill.py .
python3 -m unittest discover -s tests -q
```

行为冒烟按 `tests/README.md` 执行，用例在 `tests/cases/generator-smoke.md`。

`lint_skill.py` 检查级别声明、五段结构、标签嵌套、必填属性、步骤编号、参数重复、AOP/审计/tests 引用、绝对路径与疑似密钥等；`tests/` 里每个 `bad-*` fixture 对应一种应被拦截的错误。

## License

MIT
