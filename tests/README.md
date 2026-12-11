# skill-writer 测试

## 单元测试

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

## 行为冒烟

1. 按 `tests/cases/generator-smoke.md` 逐条执行。
2. 加载 skill：`@skill-writer`。
3. 输入 case 的“输入”，观察是否按“预期”分派、停下或返回 blockers。
4. 记录：case id、结果、失败原因、日期。
5. 改动 `SKILL.md` 或 `references/contract.md` 后必须重跑。
6. 无交互环境必须在 `confirm-0` 返回 blockers，不得假设同意。

## 文件上限

文档/模板/测试文件均 ≤200 行；`scripts/lint_skill.py` 是开发脚本，不受此限制。
