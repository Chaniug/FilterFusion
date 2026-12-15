"""产物完整性校验 — 只读检查 dist/ 输出，不改变任何文件路径或内容。

设计原则（重要）：
- 纯标准库、无网络、无写操作，可在 CI 与本地安全重复运行。
- 只检查「数据损坏」级别的问题，正常产物必然通过；刻意 **不校验时间戳**，
  因为 GitHub 定时任务常有数小时排队延迟，日期判断会制造假失败。
- 不参与规则生成，dist/ 路径仍由各合并脚本自行推导，本模块只读取。
- 基于 git HEAD 的「规则数骤降」检测在非 git 环境自动跳过；有意精简源配置时
  可设环境变量 FF_SKIP_BASELINE=1 跳过该单项。

用法：python -m scripts.validate_dist
退出码：0 = 全部通过；1 = 发现异常（问题清单打印到 stdout）。
"""

from __future__ import annotations

import base64
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

# 与 merge_rules.py / merge_dns_rules.py 的 dist_dir 推导方式保持一致（只读）
DIST_DIR: Path = Path(__file__).resolve().parent.parent / "dist"

ADBLOCK_FILES: tuple[str, ...] = ("adblock-mo.txt", "adblock-pc.txt")
DNS_FILES: tuple[str, ...] = ("dns-blocklist.txt",)
CORE_FILES: tuple[str, ...] = ADBLOCK_FILES + DNS_FILES

# 当前产物为 4~7 MB / 数十万行。1000 条只为抓「抓取全失败但旧文件残留」
# 或「合并输出被截断」这类事故，正常规则量级距离下限有 2 个数量级余量。
MIN_RULE_COUNT: int = 1000

# 与 git HEAD 中上一版产物相比，规则数低于基线的该比例即判为骤降
# （常见原因：部分规则源抓取失败，导致合并后的产物静默缩水）。
MIN_RETENTION_RATIO: float = 0.5

_VERSION_RE: re.Pattern[str] = re.compile(r"^! Version: (\d{12})\s*$", re.MULTILINE)
# AdGuard 规范要求无 padding 的 Base64：带 '=' 会被判为 invalid checksum
_CHECKSUM_RE: re.Pattern[str] = re.compile(r"^! Checksum: ([A-Za-z0-9+/]+)\s*$", re.MULTILINE)
_PLACEHOLDER_RE: re.Pattern[str] = re.compile(r"\{[A-Z][A-Z_]*\}")
_COMBINED_RE: re.Pattern[str] = re.compile(r"^! Combined rules: (\d+)\s*$", re.MULTILINE)
_BLOCKED_RE: re.Pattern[str] = re.compile(r"^! Blocked domains: (\d+)\s*$", re.MULTILINE)


def is_rule_line(line: str) -> bool:
    """是否是一条有效规则（排除注释、ABP 格式声明与空行）。"""
    stripped = line.strip()
    return bool(stripped) and not stripped.startswith(("!", "["))


def compute_checksum(content: str) -> str:
    """按 AdGuard 规范复算 checksum：去掉 Checksum 行 → MD5 → 无 padding Base64。"""
    lines = content.split("\n")
    body = "\n".join(line for line in lines if not line.startswith("! Checksum:"))
    digest = hashlib.md5(body.encode("utf-8")).digest()
    return base64.b64encode(digest).decode("utf-8").rstrip("=")


def _git_baseline_rule_count(rel_path: str) -> int | None:
    """读取 git HEAD 中同名产物的有效规则数（浅克隆可用；不可用时返回 None）。"""
    try:
        proc = subprocess.run(
            ["git", "-C", str(DIST_DIR.parent), "show", f"HEAD:{rel_path}"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            check=False,
        )
    except OSError, subprocess.SubprocessError:
        return None
    if proc.returncode != 0:
        return None
    return sum(1 for line in proc.stdout.splitlines() if is_rule_line(line))


def baseline_errors(name: str, count: int) -> list[str]:
    """对比 git HEAD 基线，检测规则数骤降（疑似部分源抓取失败导致产物缩水）。"""
    if os.environ.get("FF_SKIP_BASELINE"):
        return []
    baseline = _git_baseline_rule_count(f"dist/{name}")
    if baseline is None or baseline < MIN_RULE_COUNT:
        return []
    if count < baseline * MIN_RETENTION_RATIO:
        return [
            f"{name}: 规则数较上一版骤降（{baseline} → {count}，低于基线 {MIN_RETENTION_RATIO:.0%}），"
            "疑似部分源抓取失败；如属有意精简源配置，可设 FF_SKIP_BASELINE=1 跳过该校验"
        ]
    return []


def validate_file(path: Path, *, adblock: bool, min_rules: int = MIN_RULE_COUNT) -> tuple[list[str], int]:
    """校验单个产物文件，返回 (问题列表, 有效规则数)。

    问题列表为空即通过。只读取文件，绝不修改。
    """
    if not path.is_file():
        return [f"文件不存在: {path.name}"], 0

    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return [f"无法读取 {path.name}: {e}"], 0

    if not content.strip():
        return [f"{path.name}: 文件为空"], 0

    errors: list[str] = []
    lines = content.splitlines()
    rule_count = sum(1 for line in lines if is_rule_line(line))

    # 头部字段（只看前 30 行，避免规则正文里的花括号造成误报）
    head = "\n".join(lines[:30])
    if not _VERSION_RE.search(head):
        errors.append(f"{path.name}: 缺少有效的 ! Version 头部（应为 12 位 YYYYMMDDHHMM）")
    leftover = sorted(set(_PLACEHOLDER_RE.findall(head)))
    if leftover:
        errors.append(f"{path.name}: 头部存在未替换的占位符 {leftover[:3]}")

    if adblock:
        if not lines[0].strip() == "[Adblock Plus 2.0]":
            errors.append(f"{path.name}: 首行缺少 [Adblock Plus 2.0] 声明")
        checksum_match = _CHECKSUM_RE.search(head)
        if not checksum_match:
            errors.append(f"{path.name}: 缺少有效 ! Checksum（须为无 padding 的 Base64）")
        else:
            declared_checksum = checksum_match.group(1)
            actual_checksum = compute_checksum(content)
            if declared_checksum != actual_checksum:
                errors.append(f"{path.name}: Checksum 与内容不符（声明 {declared_checksum}，实际 {actual_checksum}）")
        combined_match = _COMBINED_RE.search(head)
        if combined_match and int(combined_match.group(1)) != rule_count:
            errors.append(f"{path.name}: 头部 Combined rules={combined_match.group(1)} 与实际 {rule_count} 条不符")
        if any(not line.strip() for line in lines):
            # AdGuard 的 TS / Rust 两种 checksum 实现对空行处理不同，
            # 文件含空行会被其中一种引擎判为 invalid checksum。
            errors.append(f"{path.name}: 存在空行，会破坏 AdGuard checksum 一致性")
    else:
        blocked_match = _BLOCKED_RE.search(head)
        if blocked_match and int(blocked_match.group(1)) != rule_count:
            errors.append(f"{path.name}: 头部 Blocked domains={blocked_match.group(1)} 与实际 {rule_count} 条不符")

    if rule_count < min_rules:
        errors.append(f"{path.name}: 有效规则仅 {rule_count} 条（下限 {min_rules}），疑似抓取或合并失败")

    return errors, rule_count


def main() -> int:
    all_errors: list[str] = []
    for name in CORE_FILES:
        problems, count = validate_file(DIST_DIR / name, adblock=name in ADBLOCK_FILES)
        if count > 0:
            problems.extend(baseline_errors(name, count))
        if problems:
            all_errors.extend(problems)
            for problem in problems:
                print(f"❌ {problem}")
        else:
            print(f"✅ {name}: {count:,} 条规则")

    if all_errors:
        print(f"\n❌ 产物完整性校验失败（{len(all_errors)} 项），已阻止部署")
        return 1

    print("\n✅ 产物完整性校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
