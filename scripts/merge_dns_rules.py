"""FilterFusion DNS 规则合并模块 — 去重、输出标准 DNS 过滤格式。"""

from __future__ import annotations

import json
import sys
import unicodedata
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from scripts.utils import DNS_FETCH_META_FILE, generate_version


class DnsRuleMerger:
    """DNS 规则合并器：读取抓取产物 → 去重 → 输出标准格式。

    DNS 规则合并比 AdBlock 规则合并简单，因为：
    - DNS 规则是 AdBlock 规则的子集，不支持元素隐藏、HTML 过滤等浏览器专属语法
    - 不需要复杂的规则分类逻辑，主要是域名去重
    - 不需要 ABP 校验和计算
    """

    __slots__ = (
        "project_root",
        "dist_dir",
        "config_dir",
        "rules_dir",
        "initial_rule_count",
        "final_rule_count",
        "start_time",
    )

    def __init__(self) -> None:
        self.project_root: Path = Path(__file__).resolve().parent.parent

        self.dist_dir: Path = self.project_root / "dist"
        self.dist_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir: Path = self.project_root / "config"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.rules_dir: Path = self.project_root / "scripts"

        # 统计信息
        self.initial_rule_count: int = 0
        self.final_rule_count: int = 0
        self.start_time: datetime = datetime.now()

    def load_metadata(self) -> dict[str, Any] | None:
        """加载 DNS 规则抓取元数据。

        元数据缺失或损坏时返回 None（由 merge() 跳过 DNS 合并）——
        这里不能 sys.exit，否则会中断 merge_all 中独立的 AdBlock 管道。
        """
        meta_path = DNS_FETCH_META_FILE

        if not meta_path.exists():
            return None

        try:
            return json.loads(meta_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as e:
            print(f"⚠️ 读取 DNS 元数据失败 {meta_path}: {e}")
            return None

    def load_header_template(self) -> str:
        """加载 DNS 规则头部模板。"""
        header_path = self.project_root / "config" / "dns.header"

        if not header_path.exists():
            print(f"❌ 找不到 DNS 头部模板 {header_path}")
            sys.exit(1)

        try:
            return header_path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"❌ 读取 DNS 头部模板失败: {e}")
            sys.exit(1)

    def generate_source_list(self, sources: list[dict[str, Any]]) -> str:
        """生成格式化的 DNS 源列表信息。"""
        source_info: list[str] = []
        for source in sources:
            status = source.get("status", "unknown")
            if status == "success":
                status_icon = "✓"
                ts = source.get("timestamp", "")
                update_info = f" (更新: {ts[:10]})" if ts else ""
            elif status == "disabled":
                status_icon = "-"
                update_info = " (已禁用)"
            else:
                status_icon = "✗"
                update_info = ""
            source_info.append(f"! - {status_icon} {source['name']}{update_info}")
        return "\n".join(source_info)

    def collect_and_dedup_rules(self, sources: list[dict[str, Any]]) -> tuple[list[str], list[dict[str, Any]], int]:
        """收集并去重 DNS 规则：主要做域名去重，不需要复杂的规则分类。"""
        # DNS 规则分类：例外规则（@@ 开头）和普通规则
        exception_rules: set[str] = set()
        normal_rules: set[str] = set()
        seen_rules: set[str] = set()
        source_stats: list[dict[str, Any]] = []

        print("收集和去重 DNS 规则:", flush=True)
        for source in sources:
            if source.get("status") != "success":
                continue
            source_path = self.rules_dir / source["file"]
            if not source_path.exists():
                continue

            source_rule_count = 0
            source_seen: set[str] = set()  # 源内去重（独立于全局）
            try:
                # 一次性读取替代逐行 IO，减少 syscall 开销
                content = source_path.read_text(encoding="utf-8", errors="replace")
                for line in content.splitlines():
                    rule = line.strip()
                    if not rule:
                        continue
                    # 与 AdBlock 管道保持同一规范化标准：非 ASCII 规则做 NFKC
                    # （如全角 ｜｜ａｄｓ．ｃｏｍ＾ → ||ads.com^），再做去重。
                    if not rule.isascii():
                        rule = unicodedata.normalize("NFKC", rule).strip()

                    # 跳过注释行（但以 ! 开头的注释保留在头部，这里跳过）
                    if rule.startswith("!"):
                        continue

                    # 跳过 AdBlock Plus 格式声明（DNS 规则不需要）
                    if rule.startswith("[Adblock"):
                        continue

                    # 源内去重计数
                    if rule in source_seen:
                        continue
                    source_seen.add(rule)
                    source_rule_count += 1

                    # 全局去重
                    if rule in seen_rules:
                        continue
                    seen_rules.add(rule)

                    # 分类：例外规则（@@ 开头）和普通规则
                    if rule.startswith("@@"):
                        exception_rules.add(rule)
                    else:
                        normal_rules.add(rule)
            except Exception as e:
                print(f"⚠️ 处理 {source['name']} DNS 出错: {e}")
            source_stats.append({"name": source["name"], "rule_count": source_rule_count})

        # 按分组分类拼接输出
        merged_lines: list[str] = []
        if exception_rules:
            merged_lines.append("! === 例外规则 Exception Rules ===")
            merged_lines.extend(sorted(exception_rules))
            merged_lines.append("")
        if normal_rules:
            merged_lines.append("! === DNS 过滤规则 DNS Blocking Rules ===")
            merged_lines.extend(sorted(normal_rules))
            merged_lines.append("")

        total = len(exception_rules) + len(normal_rules)
        print(f"收集了 {total} 条唯一 DNS 规则")
        return merged_lines, source_stats, total

    @staticmethod
    def generate_version() -> str:
        """生成版本号（委托给 scripts.utils.generate_version）。"""
        return generate_version()

    def merge(self) -> None:
        # 步骤1: 加载元数据
        metadata = self.load_metadata()
        if metadata is None:
            print("⚠️ 没有可用的 DNS 抓取元数据，跳过 DNS 合并（dist/dns-blocklist.txt 保留上次版本）")
            return
        sources = metadata.get("sources") or []

        # 检查是否有成功抓取的源
        # 注意：此处只能跳过 DNS 合并，不能 sys.exit —— 否则会中断 merge_all
        # 中独立的 AdBlock 管道（DNS 源失败不应影响 AdBlock 规则更新）。
        success_sources = [s for s in sources if s.get("status") == "success"]
        if not success_sources:
            print("⚠️ 没有成功抓取的 DNS 规则源，跳过 DNS 合并（dist/dns-blocklist.txt 保留上次版本）")
            return

        print(f"🔖 DNS: {len(success_sources)} 个源", flush=True)

        # 步骤2: 加载头部模板
        header_template = self.load_header_template()

        # 步骤3: 收集、处理和去重规则
        rules, source_stats, self.final_rule_count = self.collect_and_dedup_rules(sources)
        self.initial_rule_count = sum(s["rule_count"] for s in source_stats)

        # 步骤4: 生成版本号
        version = self.generate_version()

        # 步骤5: 生成头部（单次 format_map 替代 8 次链式 replace）
        source_list = self.generate_source_list(sources)
        now = datetime.now(UTC)  # 单次调用，消除重复
        header = header_template.format_map(
            {
                "VERSION": version,
                "TIMEUPDATED": now.strftime("%Y-%m-%d %H:%M:%S UTC"),
                "SOURCE_COUNT": str(len(success_sources)),
                "SOURCE_LIST": source_list,
                "TOTAL_RULES": str(self.final_rule_count),
                "DUPLICATES": str(self.initial_rule_count - self.final_rule_count),
                "HOMEPAGE": "https://github.com/Chaniug/FilterFusion",
                "LICENSE": "MIT License",
            }
        )

        # 构建最终内容
        content = header.rstrip("\n") + "\n" + "\n".join(rules)

        # 保存前检查规则数是否为 0
        if self.final_rule_count == 0:
            print("⚠️ 合并后 DNS 规则数为 0，不覆盖现有文件")
            return

        # 步骤6: 保存规则文件（直接写入规范文件名，不生成日期快照）
        rule_path = self.dist_dir / "dns-blocklist.txt"
        rule_path.write_text(content, encoding="utf-8")

        # 计算处理时间
        processing_time = (datetime.now() - self.start_time).total_seconds()

        # 显示摘要
        print(
            f"✅ DNS 合并完成: {self.initial_rule_count} → {self.final_rule_count} 条 (去重 {self.initial_rule_count - self.final_rule_count}, {processing_time:.2f}s) → dist/dns-blocklist.txt"
        )

        # 步骤7: 保存摘要信息
        self.save_summary(version, source_stats, processing_time)

    def save_summary(
        self,
        version: str,
        source_stats: list[dict[str, Any]],
        processing_time: float,
    ) -> None:
        """打印 DNS 合并摘要到控制台，并写入 config/dns_summary.json。"""
        summary = {
            "version": version,
            "date": datetime.now(UTC).isoformat(),
            "total_source_rules": self.initial_rule_count,
            "unique_rules": self.final_rule_count,
            "duplicates_removed": self.initial_rule_count - self.final_rule_count,
            "merge_time_seconds": round(processing_time, 2),
            "sources": source_stats,
        }

        # 落盘到 config/dns_summary.json
        summary_path = self.config_dir / "dns_summary.json"
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

        print("📊 DNS 合并摘要:")
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        print(f"📝 DNS 摘要已写入 config/dns_summary.json")


if __name__ == "__main__":
    merger = DnsRuleMerger()
    try:
        merger.merge()
    except Exception as e:
        print(f"❌ DNS 规则合并过程中发生致命错误: {e}")
        sys.exit(1)
