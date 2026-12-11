#!/usr/bin/env python3
"""Lint a light/standard SKILL.md against the skill-writer contract.

Usage:
    python3 lint_skill.py path/to/SKILL.md
    python3 lint_skill.py path/to/skill-dir
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ALLOWED_TAGS = {
    "class",
    "knowledge",
    "inputs",
    "param",
    "context",
    "func",
    "step",
    "gate",
    "loop",
    "fallback",
    "call",
    "assert",
    "output",
    "checklist",
    "guards",
    "example",
    "note",
}
COMMON_TAGS = ("class", "knowledge", "inputs", "context", "func", "output")
STANDARD_ONLY_TAGS = ("checklist", "guards")
LEVELS = ("light", "standard")

REQUIRED_ATTRS = {
    "class": ("name", "version", "level"),
    "func": ("name", "returns"),
    "param": ("name", "type", "required", "rule"),
    "step": ("n",),
    "gate": ("name", "back"),
    "loop": ("max", "back"),
    "call": ("target",),
}

PARENTS = {
    "knowledge": {"class"},
    "inputs": {"class"},
    "func": {"class"},
    "context": {"class"},
    "output": {"class"},
    "checklist": {"class"},
    "guards": {"class"},
    "note": {"class"},
    "example": {"class"},
    "param": {"inputs"},
    "step": {"func"},
    "gate": {"func"},
    "loop": {"func"},
    "fallback": {"func"},
    "assert": {"func"},
    "call": {"func", "step"},
}

SECTION_ORDER = ("knowledge", "inputs", "context", "func", "output")

LIMITS = {
    "light": {"max_lines": 120, "warn_lines": 100, "min_steps": 1, "max_steps": 2},
    "standard": {"max_lines": 200, "warn_lines": 180, "min_steps": 3, "max_steps": None},
}

ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ABS_PATH_RE = re.compile(
    r"(?<![\w.~-])/(?:home|Users|root|tmp|var|opt|etc|mnt|srv|private|usr|bin)/"
)
HOME_PATH_RE = re.compile(r"(?<![\w])~/(?=[\w.])")
WIN_PATH_RE = re.compile(r"\b[A-Za-z]:\\")
FENCE_RE = re.compile(r"^(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
TAG_RE = re.compile(
    r"<(?P<close>/)?(?P<name>[A-Za-z][A-Za-z0-9-]*)"
    r"(?P<attrs>\s[^<>]*?)?(?P<selfclose>/)?>"
)
ATTR_RE = re.compile(r'([A-Za-z][\w-]*)="([^"]*)"')
CHECKBOX_RE = re.compile(r"^\s*-\s*\[[ xX]\]", re.MULTILINE)
SECRET_RES = (
    ("OpenAI-style key", re.compile(r"sk-[A-Za-z0-9]{16,}")),
    ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (
        "credential assignment",
        re.compile(
            r"(?i)(password|passwd|api[_-]?key|secret)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}"
        ),
    ),
)


@dataclass
class Result:
    level: str
    check: str
    message: str


@dataclass
class TagEvent:
    name: str
    closing: bool
    selfclosing: bool
    attrs: dict[str, str]


def split_frontmatter(text: str) -> tuple[str | None, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "\n".join(lines[1:index]), "\n".join(lines[index + 1 :])
    return None, text


def strip_code(text: str) -> tuple[str, bool]:
    kept: list[str] = []
    in_fence = False
    marker = ""
    for line in text.splitlines():
        stripped = line.strip()
        match = FENCE_RE.match(stripped)
        if match:
            if not in_fence:
                in_fence = True
                marker = match.group(1)
            elif match.group(1) == marker:
                in_fence = False
                marker = ""
            kept.append("")
            continue
        kept.append("" if in_fence else line)
    cleaned = INLINE_CODE_RE.sub("", "\n".join(kept))
    return cleaned, in_fence


def parse_tags(
    body: str,
) -> tuple[dict[str, int], list[str], list[str], list[TagEvent]]:
    counts: dict[str, int] = {}
    errors: list[str] = []
    warnings: list[str] = []
    events: list[TagEvent] = []
    stack: list[str] = []
    for match in TAG_RE.finditer(body):
        name = match.group("name").lower()
        closing = bool(match.group("close"))
        selfclosing = bool(match.group("selfclose"))
        if name == "role":
            errors.append("标签 <role> 已废弃，请改用 <knowledge>")
            continue
        if name not in ALLOWED_TAGS:
            errors.append(f"标签 <{name}> 不在词典内")
            continue
        attrs: dict[str, str] = {}
        if not closing:
            attrs = dict(ATTR_RE.findall(match.group("attrs") or ""))
            for required in REQUIRED_ATTRS.get(name, ()):
                if not attrs.get(required):
                    errors.append(f"<{name}> 缺少属性 {required}")
            if name == "param" and not selfclosing:
                errors.append("param 必须自闭合，写成 <param .../>")
            if name == "param" and attrs.get("required") not in (None, "true", "false"):
                errors.append("param 的 required 只能是 true 或 false")
            if name == "class":
                level = attrs.get("level")
                if level and level not in LEVELS and "{{" not in level:
                    errors.append('class 的 level 只能是 light 或 standard')
        events.append(TagEvent(name, closing, selfclosing, attrs))
        if closing:
            if not stack:
                errors.append(f"多余的结束标签 </{name}>")
                continue
            expected = stack.pop()
            if expected != name:
                errors.append(f"标签未正确闭合：期望 </{expected}>，实际 </{name}>")
            continue
        counts[name] = counts.get(name, 0) + 1
        if not selfclosing:
            stack.append(name)
    if stack:
        errors.append("未闭合标签：" + "、".join(f"<{name}>" for name in stack))
    if not counts:
        warnings.append("正文没有结构标签")
    return counts, errors, warnings, events


def validate_layout(
    events: list[TagEvent],
) -> tuple[list[str], dict[str, list[int]], list[str], list[tuple[str, str]]]:
    errors: list[str] = []
    stack: list[TagEvent] = []
    positions: dict[str, int] = {}
    func_steps: dict[str, list[int]] = {}
    func_names: list[str] = []
    param_names: list[str] = []
    gate_records: list[tuple[str, str]] = []
    section_counts: dict[str, int] = {}
    class_seen = False
    class_closed = False
    after_class_reported = False

    def nearest_func() -> TagEvent | None:
        for entry in reversed(stack):
            if entry.name == "func":
                return entry
        return None

    for index, event in enumerate(events):
        if event.closing:
            if stack and stack[-1].name == event.name:
                closed = stack.pop()
                if closed.name == "class":
                    class_closed = True
            continue

        parent = stack[-1].name if stack else None
        if class_closed and not after_class_reported:
            errors.append("</class> 之后不应再出现标签")
            after_class_reported = True

        if event.name == "class":
            if parent is not None:
                errors.append("<class> 必须是根标签")
            if class_seen:
                errors.append("只允许一个 <class> 根标签")
            class_seen = True
        else:
            allowed = PARENTS.get(event.name)
            if allowed is not None and parent not in allowed:
                expected = "、".join(f"<{name}>" for name in sorted(allowed))
                errors.append(
                    f"<{event.name}> 应位于 {expected} 内，当前父级："
                    f"{'<' + parent + '>' if parent else '根'}"
                )

        if event.name in SECTION_ORDER:
            positions.setdefault(event.name, index)
        section_counts[event.name] = section_counts.get(event.name, 0) + 1

        if event.name == "func":
            func_name = event.attrs.get("name", "")
            if func_name:
                if func_name in func_names:
                    errors.append(f"<func> 名称重复：{func_name}")
                else:
                    func_names.append(func_name)
                func_steps.setdefault(func_name, [])
        elif event.name == "param":
            param_name = event.attrs.get("name", "")
            if param_name:
                if param_name in param_names:
                    errors.append(f"<param> 名称重复：{param_name}")
                else:
                    param_names.append(param_name)
        elif event.name == "step":
            func = nearest_func()
            if func is not None:
                func_name = func.attrs.get("name", "")
                raw = event.attrs.get("n", "")
                try:
                    number = int(raw)
                except ValueError:
                    errors.append(f"<step> 的 n 必须是整数，当前：{raw!r}")
                else:
                    func_steps.setdefault(func_name, []).append(number)
        elif event.name == "gate":
            func = nearest_func()
            gate_records.append(
                (event.attrs.get("back", ""), func.attrs.get("name", "") if func else "")
            )

        if not event.selfclosing:
            stack.append(event)

    if not class_seen:
        errors.append("缺少 <class> 根标签")
    first = next((event for event in events if not event.closing), None)
    if first is not None and first.name != "class":
        errors.append("<class> 必须是最外层且第一个标签")

    for section in ("knowledge", "inputs", "context", "output"):
        if section_counts.get(section, 0) > 1:
            errors.append(f"<{section}> 只能出现一次")

    if all(section in positions for section in SECTION_ORDER):
        sequence = [positions[section] for section in SECTION_ORDER]
        if sequence != sorted(sequence):
            errors.append(
                "五段顺序应为：知识库 → 输入参数 → 背景约束 → 逻辑链条 → 输出格式"
            )

    for func_name, numbers in func_steps.items():
        if numbers != list(range(len(numbers))):
            errors.append(
                f"func {func_name or '?'} 的 <step> n 必须从 0 连续递增，"
                f"当前：{numbers}"
            )

    return errors, func_steps, func_names, gate_records


def detect_level(path: Path, class_attrs: dict[str, str]) -> tuple[str | None, str]:
    raw = (class_attrs.get("level") or "").strip()
    if raw in LEVELS:
        return raw, "class 属性"
    if ".light." in path.name:
        return "light", "文件名"
    if ".standard." in path.name:
        return "standard", "文件名"
    return None, ""


def lint_file(path: Path) -> list[Result]:
    results: list[Result] = []

    def add(level: str, check: str, message: str) -> None:
        results.append(Result(level, check, message))

    if not path.exists():
        add("fail", "path", f"文件不存在：{path}")
        return results

    if path.is_dir():
        path = path / "SKILL.md"
        if not path.exists():
            add("fail", "path", f"目录下没有 SKILL.md：{path.parent}")
            return results

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    frontmatter, body = split_frontmatter(text)

    # 1. frontmatter
    version_value = ""
    if frontmatter is None:
        add("fail", "frontmatter", "缺少以 --- 包裹的 frontmatter")
        meta: dict[str, str] = {}
    else:
        meta = {}
        for line in frontmatter.splitlines():
            match = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
            if match:
                meta[match.group(1)] = match.group(2).strip().strip("\"'")
        missing = [key for key in ("name", "description") if not meta.get(key)]
        if missing:
            add("fail", "frontmatter", "缺少必填字段：" + "、".join(missing))
        else:
            add("pass", "frontmatter", "name、description 已填写")
        version = re.search(r"(?m)^\s+version:\s*[\"']?([\w.\-]+)", frontmatter)
        if not version:
            add("warn", "frontmatter", "metadata.version 未设置")
        else:
            version_value = version.group(1)
            add("pass", "frontmatter-version", f"version={version_value}")

    # 2. description
    description = meta.get("description", "")
    if description:
        if len(description) < 20:
            add("warn", "description", f"仅 {len(description)} 字符，可能缺少触发信息")
        elif "触发" not in description:
            add("warn", "description", "没有写明触发词")
        else:
            add("pass", "description", f"{len(description)} 字符，含触发说明")
    else:
        add("fail", "description", "description 为空，模型无法发现该技能")

    # 3. id
    skill_id = path.resolve().parent.name
    if path.name == "SKILL.md":
        if not ID_RE.match(skill_id):
            add("fail", "id", f"目录名不是 kebab-case：{skill_id}")
        elif len(skill_id) > 64:
            add("fail", "id", f"ID 超过 64 字符：{skill_id}")
        else:
            add("pass", "id", f"ID={skill_id}")
    else:
        add("pass", "id", f"非 SKILL.md（{path.name}），跳过 ID 检查")

    # 4. tags and level
    clean_body, unbalanced = strip_code(body)
    counts, tag_errors, tag_warnings, events = parse_tags(clean_body)
    class_match = re.search(r"<class\s[^>]*>", clean_body)
    class_attrs = dict(ATTR_RE.findall(class_match.group(0))) if class_match else {}
    level, level_source = detect_level(path, class_attrs)
    level_known = level is not None
    effective = level or "standard"
    if level:
        add("pass", "level", f"{level}（来自{level_source}）")
    elif path.name == "SKILL.md":
        add("fail", "level", '无法确定级别：<class> 必须带 level="light|standard"')
    else:
        add("warn", "level", "无法推断级别，按 standard 检查")

    # 5. structure
    required = list(COMMON_TAGS)
    if level == "standard":
        required += list(STANDARD_ONLY_TAGS)
    missing_tags = [tag for tag in required if tag not in counts]
    if missing_tags:
        add("fail", "structure", "缺少必需标签：" + "、".join(f"<{tag}>" for tag in missing_tags))
    elif level_known:
        add("pass", "structure", f"{level} 五段结构齐全")
    else:
        add("pass", "structure", "五段基础标签齐全")

    # 5b. intake rule: acquire -> derive -> ask before generating
    inputs_match = re.search(r"<inputs>(.*?)</inputs>", clean_body, re.DOTALL)
    inputs_text = inputs_match.group(1) if inputs_match else ""
    has_intake = (
        "生成前" in inputs_text
        and "推导" in inputs_text
        and ("提问" in inputs_text or "追问" in inputs_text)
        and "假设" in inputs_text
    )
    if not inputs_text:
        add("fail", "intake", "缺少 <inputs>，无法确认参数获取与补充要求")
    elif has_intake:
        add("pass", "intake", "已声明生成前完成参数获取与补充")
    else:
        add(
            "fail",
            "intake",
            "<inputs> 必须写明“生成前必须完成参数获取与补充……能推导的标注推导依据，"
            "不可推导的必须提问到明确，否则标注假设”",
        )

    # 5c. dashboard rule: every step must close with a status dashboard
    output_match = re.search(r"<output>(.*?)</output>", clean_body, re.DOTALL)
    output_text = output_match.group(1) if output_match else ""
    has_dashboard = "仪表盘" in output_text and "收口" in output_text
    if not output_text:
        add("fail", "dashboard", "缺少 <output>，无法确认仪表盘收口要求")
    elif has_dashboard:
        add("pass", "dashboard", "已声明每步收口输出仪表盘")
    else:
        add(
            "fail",
            "dashboard",
            "<output> 必须写明“每步收口输出仪表盘：当前步骤、已走步骤、下一步、活动约束；"
            "过闸门、发生回退、交付前输出完整版”",
        )

    # 5d. standard AOP aspects, strategy, audit, and tests
    context_match = re.search(r"<context>(.*?)</context>", clean_body, re.DOTALL)
    context_text = context_match.group(1) if context_match else ""
    # Content keywords may sit inside inline code (`tests/...`), so read raw text
    # for the note/output checks instead of the code-stripped body.
    note_match = re.search(r"<note>(.*?)</note>", body, re.DOTALL)
    note_text = note_match.group(1) if note_match else ""
    output_raw_match = re.search(r"<output>(.*?)</output>", body, re.DOTALL)
    output_raw = output_raw_match.group(1) if output_raw_match else ""
    func_blocks = re.findall(r"<func\b[^>]*>(.*?)</func>", clean_body, re.DOTALL)
    func_text = "\n".join(func_blocks)
    has_aspects = (
        "切面" in context_text
        and "生成策略" in context_text
        and any(word in context_text for word in ("单线", "并行", "主线"))
    )
    has_audit = "审计" in func_text or "audit" in func_text.lower()
    test_text = note_text + "\n" + output_raw
    has_tests = "tests/" in test_text and ("回归" in test_text or "压力" in test_text)
    if level_known and effective == "standard":
        if has_aspects:
            add("pass", "aspects", "已声明 5 切面与生成策略")
        else:
            add(
                "fail",
                "aspects",
                "<context> 必须写 5 切面与生成策略（单线/并行/主线）",
            )
        if has_audit:
            add("pass", "audit", "已声明审计核/audit 步骤")
        else:
            add("fail", "audit", "<func> 必须有审计步骤，或 <assert> 写审计/双核")
        if has_tests:
            add("pass", "tests", "已引用 tests/ 回归与压力")
        else:
            add("fail", "tests", "<note> 或 <output> 必须引用 tests/ 与回归/压力")
    elif level_known:
        add("pass", "aspects", "light 不强制 AOP 切面")
        add("pass", "audit", "light 不强制审计步骤")
        add("pass", "tests", "light 不强制 tests/")
    else:
        add("warn", "aspects", "级别未知，跳过 AOP 检查")
        add("warn", "audit", "级别未知，跳过审计检查")
        add("warn", "tests", "级别未知，跳过 tests 检查")

    # 6. tags
    if tag_errors:
        add("fail", "tags", "；".join(tag_errors))
    else:
        add("pass", "tags", f"{sum(counts.values())} 个结构标签，均已闭合")
    for warning in tag_warnings:
        add("warn", "tags", warning)

    # 7. layout / numbering / gate back
    layout_errors, func_steps, func_names, gate_records = validate_layout(events)
    if layout_errors:
        add("fail", "layout", "；".join(layout_errors))
    else:
        add("pass", "layout", "根节点、嵌套、五段顺序、名称唯一性均正确")

    numbering_errors = []
    for func_name, numbers in func_steps.items():
        if numbers != list(range(len(numbers))):
            numbering_errors.append(
                f"func {func_name or '?'} 的 step n 当前为 {numbers}"
            )
    if numbering_errors:
        add("fail", "numbering", "；".join(numbering_errors))
    else:
        add("pass", "numbering", "step 编号连续且唯一")

    gate_back_errors = []
    for back, func_name in gate_records:
        if not back:
            continue
        if back.startswith("step "):
            target = back[len("step ") :].strip()
            try:
                number = int(target)
            except ValueError:
                gate_back_errors.append(f"gate back 的 step 目标无效：{back!r}")
                continue
            if func_name and number not in func_steps.get(func_name, []):
                gate_back_errors.append(
                    f"gate back 指向不存在的 step：{back}（func {func_name}）"
                )
        elif back not in func_names:
            gate_back_errors.append(f"gate back 指向不存在的目标：{back}")
    if gate_back_errors:
        add("fail", "gate-back", "；".join(gate_back_errors))
    else:
        add("pass", "gate-back", "回退目标均存在")

    # 8. class / signature
    if counts.get("class", 0) > 1:
        add("fail", "class", "只允许一个 <class> 根标签")
    elif not class_match:
        add("fail", "class", "没有 <class> 根标签")
    else:
        if path.name == "SKILL.md" and class_attrs.get("name") and class_attrs["name"] != skill_id:
            add("warn", "class", f"class name 与目录不一致：{class_attrs['name']} != {skill_id}")
        if (
            version_value
            and class_attrs.get("version")
            and class_attrs["version"] != version_value
        ):
            add(
                "warn",
                "class",
                f"class version 与 frontmatter 不一致："
                f"{class_attrs['version']} != {version_value}",
            )

    params = counts.get("param", 0)
    funcs = counts.get("func", 0)
    asserts = counts.get("assert", 0)
    if params < 1:
        add("fail", "params", "至少需要 1 个 <param>")
    else:
        add("pass", "params", f"{params} 个入参")
    if funcs < 1:
        add("fail", "funcs", "至少需要 1 个 <func>")
    elif effective == "light" and funcs > 1 and level_known:
        add("warn", "funcs", f"light 建议只保留 1 个 <func>，当前 {funcs} 个")
    else:
        add("pass", "funcs", f"{funcs} 个函数")

    # 9. steps / control flow
    steps = counts.get("step", 0)
    gates = counts.get("gate", 0)
    loops = counts.get("loop", 0)
    fallbacks = counts.get("fallback", 0)
    if not level_known:
        pass
    else:
        limits = LIMITS[effective]
        if steps < limits["min_steps"]:
            add("fail", "steps", f"{effective} 至少需要 {limits['min_steps']} 个 <step>，当前 {steps}")
        elif limits["max_steps"] is not None and steps > limits["max_steps"]:
            add("fail", "steps", f"light 最多 {limits['max_steps']} 个 <step>，当前 {steps}")
        else:
            add("pass", "steps", f"{steps} 个步骤")

        if effective == "standard":
            if funcs and not any(len(numbers) >= 3 for numbers in func_steps.values()):
                add("fail", "steps-func", "standard 至少一个 <func> 需要 3 个 <step>")
            else:
                add("pass", "steps-func", "至少一个函数包含 3 个以上步骤")
            if gates < 1:
                add("fail", "gate", "standard 至少需要 1 个 <gate>")
            else:
                add("pass", "gate", f"{gates} 个闸门")
            if asserts < 1:
                add("fail", "assert", "standard 至少需要 1 个 <assert>")
            else:
                add("pass", "assert", f"{asserts} 条不变量")
            if loops and not fallbacks:
                add("fail", "fallback", "有 <loop> 但没有 <fallback>")
            elif loops:
                add("pass", "fallback", f"{loops} 个循环，{fallbacks} 个失败返回")
        else:
            if gates:
                add("fail", "gate", "light 不应使用 <gate>，请升级为 standard")
            if loops:
                add("fail", "loop", "light 不应使用 <loop>，请升级为 standard")
            if asserts:
                add("fail", "assert", "light 不应使用 <assert>，请升级为 standard")

    # 10. checklist
    checks = len(CHECKBOX_RE.findall(body))
    if not level_known:
        pass
    elif effective == "standard":
        if checks < 3:
            add("fail", "checklist", f"standard 至少需要 3 个勾选项，当前 {checks}")
        else:
            add("pass", "checklist", f"{checks} 个勾选项")
    elif checks and checks < 3:
        add("warn", "checklist", f"已提供 checklist，但只有 {checks} 条")
    else:
        add("pass", "checklist", f"checklist 可选，当前 {checks} 条")

    # 11. size
    if level_known:
        line_count = len(lines)
        limits = LIMITS[effective]
        if line_count > limits["max_lines"]:
            add("fail", "size", f"{line_count} 行，超过 {effective} 上限 {limits['max_lines']}")
        elif line_count > limits["warn_lines"]:
            add("warn", "size", f"{line_count} 行，接近 {effective} 上限 {limits['max_lines']}")
        else:
            add("pass", "size", f"{line_count} 行（{effective} 上限 {limits['max_lines']}）")

    # 12. paths
    if ABS_PATH_RE.search(text) or WIN_PATH_RE.search(text):
        add("fail", "paths", "出现绝对路径，改用相对技能目录的路径")
    elif HOME_PATH_RE.search(text):
        add("warn", "paths", "出现 ~/ 个人目录路径，确认是否必要")
    else:
        add("pass", "paths", "未发现绝对路径")

    # 13. secrets
    secret_hits = [name for name, pattern in SECRET_RES if pattern.search(text)]
    if secret_hits:
        add("fail", "secrets", "疑似密钥：" + "、".join(secret_hits))
    else:
        add("pass", "secrets", "未发现疑似密钥")

    # 14. code fences
    if unbalanced:
        add("warn", "fences", "代码块围栏未闭合")
    else:
        add("pass", "fences", "代码块围栏完整")

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint a light/standard OpenCode SKILL.md")
    parser.add_argument("paths", nargs="+", help="SKILL.md 或技能目录")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = parser.parse_args()

    report: dict[str, list[dict[str, str]]] = {}
    exit_code = 0
    for raw in args.paths:
        path = Path(raw).expanduser()
        results = lint_file(path)
        report[str(path)] = [asdict(result) for result in results]
        if any(result.level == "fail" for result in results):
            exit_code = 1

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return exit_code

    for target, entries in report.items():
        print(f"\n{target}")
        for entry in entries:
            print(f"  {entry['level'].upper():4}  {entry['check']:<20} {entry['message']}")
        fails = sum(1 for entry in entries if entry["level"] == "fail")
        warns = sum(1 for entry in entries if entry["level"] == "warn")
        passes = sum(1 for entry in entries if entry["level"] == "pass")
        print(f"  -> {passes} pass, {warns} warn, {fails} fail")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
