"""FilterFusion 公共工具模块 — 跨脚本复用的纯函数与路径常量。"""

from __future__ import annotations

import tempfile
from datetime import UTC, datetime
from pathlib import Path

# 抓取 → 合并 之间的元数据中转目录：集中定义，避免路径魔法字符串散落多个脚本。
META_DIR: Path = Path(tempfile.gettempdir()) / "filterfusion"
FETCH_META_FILE: Path = META_DIR / "fetch_meta.json"
DNS_FETCH_META_FILE: Path = META_DIR / "dns_fetch_meta.json"


def meta_file(name: str) -> Path:
    """返回抓取元数据文件路径（统一位于系统临时目录的 filterfusion/ 下）。"""
    return META_DIR / name


def generate_version() -> str:
    """生成版本号（YYYYMMDDHHMM，UTC 精确到分钟，可区分当天多次提交）。"""
    now = datetime.now(UTC)
    return f"{now.year}{now.month:02d}{now.day:02d}{now.hour:02d}{now.minute:02d}"
