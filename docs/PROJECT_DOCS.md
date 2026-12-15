# FilterFusion 项目文档

> **版本**: 2.0 | **最后更新**: 2026-11-06 | **许可证**: MIT

---

## 目录

- [1. 项目概述](#1-项目概述)
- [2. 项目架构](#2-项目架构)
- [3. 目录结构](#3-目录结构)
- [4. 核心组件详解](#4-核心组件详解)
  - [4.1 规则源配置 (`config/sources.yaml`)](#41-adblock-规则源配置-configsourcesyaml)
  - [4.2 抓取脚本 (`scripts/fetch_rules.py`)](#42-抓取脚本-scriptsfetch_rulespy)
  - [4.3 合并脚本 (`scripts/merge_rules.py`)](#43-合并脚本-scriptsmerge_rulespy)
  - [4.4 输出头部模板 (`config/default.header`)](#44-输出头部模板-configdefaultheader)
- [5. 工作流程](#5-工作流程)
  - [5.1 本地使用](#51-本地使用)
  - [5.2 自动流水线 (GitHub Actions)](#52-自动流水线-github-actions)
- [6. 输出产物](#6-输出产物)
- [7. 部署与订阅](#7-部署与订阅)
- [8. 维护与自定义](#8-维护与自定义)
- [9. 技术细节](#9-技术细节)

---

## 1. 项目概述

FilterFusion 是一个**自动化广告过滤规则聚合工具**，由 [Chaniug](https://github.com/Chaniug) 开发维护。

### 核心能力

| 能力 | 说明 |
|------|------|
| 多源聚合 | 自动从 AdGuard Mobile、AdGuard Chinese、Chaniug AdSuper 等多个源抓取 AdBlock 规则，分为移动端 (M) 和电脑端 (P) 两类 |
| DNS 规则支持 | 自动从 AdGuard DNS、HaGeZi DNS 等多个源抓取 DNS 过滤规则 |
| 智能去重 | 基于 Unicode NFKC 规范化 + 类型化键值实现全局去重（AdBlock 和 DNS 规则） |
| 分类输出 | 按规则语义（例外/HTML过滤/正则/特殊参数/普通屏蔽）分类组织（AdBlock 规则） |
| 简化合并 | DNS 规则合并简化（主要是域名去重，不需要复杂分类） |
| 自动更新 | GitHub Actions 每日自动抓取、合并、发布（AdBlock + DNS） |
| 多 CDN 分发 | 支持 fastly.jsdelivr.net（首推）/ GitHub Raw / gh.llkk.cc 三条订阅线路 |

### 适用范围

**AdBlock 规则**（浏览器广告拦截）：
- **uBlock Origin** (桌面版/移动版)
- **AdGuard** (桌面版/移动版/浏览器扩展)
- **Adblock Plus** (ABP)
- **Brave 浏览器**
- 任何兼容 Adblock Plus 语法的的广告拦截工具

**DNS 过滤规则**（网络级广告拦截）：
- **AdGuard Home**
- **Pi-hole**
- **Clash**
- **Surge**
- **Quantumult X**
- 任何支持 DNS 过滤规则的工具

---

## 2. 项目架构

### 数据流图

```mermaid
flowchart LR
    subgraph ADBLOCK["AdBlock 规则流水线"]
        direction LR
        A1[("config/<br/>sources.yaml")] -->|M 类源| B1["fetch_all.py<br/>统一入口并发抓取<br/>httpx + HTTP/2"]
        B1 --> C1[("scripts/*.txt<br/>原始规则")]
        B1 --> M1[("临时目录/<br/>fetch_meta.json<br/>下次抓取作废")]
        C1 --> D1["merge_all.py → merge_custom<br/>按 custom_rules 引用 ID<br/>分类 → 去重 → 排序"]
        D1 --> E1a[("dist/<br/>adblock-mo.txt")]
        D1 --> E1b[("dist/<br/>adblock-pc.txt")]
        D1 --> E1c[("dist/<br/>自定义组合规则.txt")]
        D1 -->|控制台输出| F1["📊 合并摘要<br/>(打印至 CI 日志)"]
    end

    subgraph DNS["DNS 过滤规则流水线"]
        direction LR
        A2[("config/<br/>dns_sources.yaml")] -->|配置源 URL| B2["fetch_dns_rules.py<br/>异步并发下载<br/>httpx + HTTP/2"]
        B2 --> C2[("scripts/dns_*.txt<br/>DNS 原始规则")]
        B2 --> M2[("临时目录/<br/>dns_fetch_meta.json<br/>下次抓取作废")]
        C2 --> D2["merge_dns_rules.py<br/>去重合并<br/>简化处理"]
        D2 --> E2[("dist/<br/>dns-blocklist.txt")]
        D2 -->|控制台输出| F2["📊 DNS 合并摘要<br/>(打印至 CI 日志)"]
    end

    style ADBLOCK fill:#ebf5ff,stroke:#2196f3
    style DNS fill:#f3e5f5,stroke:#9c27b0
```

> **图上**: AdBlock 规则流水线按类别（移动端/电脑端）分叉输出，共享一次抓取结果。

### 四阶段流水线

```mermaid
flowchart LR
    S1["📋 阶段 1<br/>配置"] -->|sources.yaml<br/>dns_sources.yaml| S2["⬇️ 阶段 2<br/>抓取"]
    S2 -->|原始规则 + 元数据| S3["🔀 阶段 3<br/>合并去重"]
    S3 -->|主文件 + 归档| S4["📤 阶段 4<br/>输出发布"]

    style S1 fill:#e3f2fd,stroke:#1976d2
    style S2 fill:#fff3e0,stroke:#f57c00
    style S3 fill:#e8f5e9,stroke:#388e3c
    style S4 fill:#fce4ec,stroke:#c62828
```

| 阶段 | 输入 | 处理 | 输出 |
|------|------|------|------|
| 配置 | `config/sources.yaml` | 定义规则源 URL、名称、类别、ID、组合规则 | — |
| 抓取 | 各源 URL | HTTP GET 下载，计算 SHA256 哈希 | `scripts/*.txt`（临时文件，CI 提交前清理） |
| 合并 | 原始规则文件 + header 模板 | Unicode 规范化 → 分类 → 去重 → 排序 | `dist/adblock-mo.txt` |
| 输出 | 合并结果 | 写入主文件、摘要打印至控制台 | `dist/adblock-mo.txt` |

---

## 3. 目录结构

```
FilterFusion/
├── .github/workflows/         # CI/CD 工作流
│   ├── daily-update.yaml      # 每日自动更新（含 Pages 部署）
│   └── weekly-release.yml     # 双周快照发布（周日触发 + 奇数周 gate）
├── assets/
│   └── preview.png            # 项目预览图
├── config/
│   ├── default.header         # AdBlock 规则输出头部模板
│   ├── dns.header             # DNS 规则输出头部模板
│   ├── sources.yaml           # AdBlock 规则源配置（YAML）
│   ├── dns_sources.yaml       # DNS 规则源配置（YAML）
│   ├── summary.json           # AdBlock 合并摘要（自动生成，不入库）
│   └── dns_summary.json       # DNS 合并摘要（自动生成，不入库）
├── dist/                      # 输出产物（自动生成，核心文件 + 可选自定义组合文件）
│   ├── adblock-mo.txt         # AdBlock 移动端规则（custom_rules 驱动）
│   ├── adblock-pc.txt         # AdBlock 电脑端规则（custom_rules 驱动）
│   ├── dns-blocklist.txt      # DNS 过滤规则
│   └── *.txt                  # 自定义组合规则文件（由 sources.yaml 的 custom_rules 生成）
├── scripts/
│   ├── __init__.py             # Python 包标识
│   ├── base_fetcher.py        # 抓取基类（共享逻辑 + URL 去重下载）
│   ├── run_all.py             # CI 一键入口（单进程抓取 + 合并）
│   ├── utils.py               # 公共纯函数（版本号生成）
│   └── validate_dist.py       # 产物完整性校验（只读）
│   ├── fetch_all.py           # 统一抓取入口（并发执行 AdBlock + DNS 抓取）
│   ├── fetch_rules.py         # AdBlock 规则抓取脚本
│   ├── merge_all.py           # 统一合并入口（DNS 合并 + AdBlock custom_rules 组合规则）
│   ├── merge_rules.py         # AdBlock 规则合并去重脚本
│   ├── fetch_dns_rules.py     # DNS 规则抓取脚本
│   ├── merge_dns_rules.py     # DNS 规则合并去重脚本
│   ├── *.txt                  # 各源下载的原始规则文件（CI 运行后自动清理）
│   ├── dns_*.txt              # DNS 各源下载的原始规则文件（CI 运行后自动清理）
│   └── __pycache__/           # Python 字节码缓存（CI 运行后自动清理）
├── docs/                      # 项目文档
│   ├── PROJECT_DOCS.md        # 完整项目文档
│   ├── PROJECT_LOG.md         # 开发日志
│   └── wiki/                  # 分篇 Wiki
├── .gitignore
├── CNAME                      # 自定义域名（隐藏）
├── LICENSE                    # MIT 许可证
├── README.md                  # 中文说明文档
├── README_EN.md               # 英文说明文档
├── requirements.txt           # Python 依赖
└── pyproject.toml             # 现代 Python 项目配置
```

---

## 4. 核心组件详解

### 4.1 AdBlock 规则源配置 (`config/sources.yaml`)

**文件格式**: YAML，含 `sources`（规则源列表）和可选的 `custom_rules`（自定义组合规则）两段。

- `category: mo` — 手机端规则 (Mobile)，也兼容旧全称 `mobile`
- `category: pc` — 电脑端规则 (PC/Desktop)
- `category: bo` — 两端共用 (Both)，展开为 mobile + pc 两条记录，按 URL 去重只下载一次，也兼容旧全称 `both`
- 每个 AdBlock 源需 `name`、`category`、`url`、`id` 四个字段（`id` 是唯一短编号，被 `custom_rules` 按 ID 引用）
- **源说明注释**（可选）：在某个源上方加一行 `#` 注释，说明该源的用途，脚本会忽略注释，仅给人看

```yaml
# FilterFusion 规则源配置
# category: mo(手机端) / pc(电脑端) / bo(两端共用，同 URL 只下载一次)
#   也兼容旧全称 mobile / pc / both
# YAML 对大小写敏感，所有值建议用小写
# 存在即启用，行首 # 注释即禁用
# 给源写说明：在某个源上方加一行 # 注释即可（脚本忽略）

sources:
  # ===== 手机端 (Mobile) =====
  # AdGuard 官方移动端过滤规则（默认手机端拦截）
  - name: AdGuard Mobile
    category: mo
    url: https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_11_Mobile/filter.txt
    id: m1

  # AdGuard 实验性补充规则（清理弹窗、额外广告元素）
  - name: Adguard Extra
    category: mo
    url: https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_5_Experimental/filter.txt
    id: m2

  # ===== 两端共用 (Both) =====
  # AdGuard 中文广告过滤规则（手机端 + 电脑端共用）
  - name: AdGuard Chinese
    category: bo
    url: https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_224_Chinese/filter.txt
    id: b1

  # ===== 电脑端 (PC) =====
  # AdGuard 桌面端基础过滤规则（默认电脑端拦截）
  - name: AdGuard Base
    category: pc
    url: https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_2_Base/filter.txt
    id: p1

# ===== 自定义组合规则 =====
# 按 ID 引用已抓取的源，合并去重后输出标准 ABP 格式到 dist/
custom_rules:
  - output: exten.txt
    sources: [m1, m2, b1]
  # - output: test.txt
  #   sources: [m1, b1]
```

**配置规则**：
- **启用规则源**: 在 `sources` 列表下添加一项，填写 `name` / `category` / `url` / `id`
- **禁用规则源**: 将该项用 `#` 注释掉或直接删除
- **ID 唯一性**: 每个 AdBlock 源的 `id` 必须唯一；重复 ID、引用不存在的源 ID、重复 `output`、非法 `category`/`url` 均在加载配置时 fail-fast 终止（不再静默跳过）
- **B（bo）去重**: `category: bo` 展开为 mobile+pc 两条记录，URL 相同时只下载一次，结果共享
- **组合规则**: `custom_rules` 段定义所有 AdBlock 产出文件，`output` 指定文件名，`sources` 用 ID 列表引用已抓取的源，`description` 可选（自定义描述文本）

当前配置了 **6 个启用的规则源**（both 源去重下载）：

| ID | 源名称 | category | 类型 |
|:--:|--------|:---:|------|
| m1 | AdGuard Mobile | mo | AdGuard 移动端过滤规则 |
| m2 | Adguard Extra | mo | AdGuard 额外优化规则 |
| m3 | Adguard Mobilestandard | mo | AdGuard 移动端优化版 |
| b1 | AdGuard Chinese | bo | AdGuard 中文规则（两端共用） |
| b2 | Chaniug AdSuper | bo | 作者自维护补充规则（两端共用） |
| p1 | AdGuard Base | pc | AdGuard 桌面端基础规则 |

### 4.2 统一抓取入口 (`scripts/fetch_all.py`)

**统一入口脚本**，在单进程中同时执行 AdBlock 和 DNS 规则抓取。

```python
await asyncio.gather(fetch_adblock(), fetch_dns())
```

- 共享同一个 `httpx.AsyncClient` 事件循环，消除重复 Python 进程启动
- CI 中一次 `uv run` 完成所有抓取工作
- 内部依次调用 `fetch_rules.main()` 和 `fetch_dns_rules.main()`

**命令行使用**:
```bash
python -m scripts.fetch_all
```

### 4.3 抓取脚本 (`scripts/fetch_rules.py`)

**类**: `RuleFetcher`

**核心逻辑**：
1. 读取 `config/sources.yaml`，解析 `sources` 段（含 name / category / url / id）和 `custom_rules` 段（含 output / sources / 可选 description）
2. 对每个源发起异步 HTTP GET 请求下载规则文件（`httpx.AsyncClient` + HTTP/2 多路复用）
3. 计算下载内容的 SHA256 哈希值
4. 保存到 `scripts/` 目录（文件名由源名称安全转换而来）
5. 写入元数据到系统临时目录（`fetch_meta.json`；每次抓取开始作废旧记录，写完以临时文件 + 原子替换落盘）

**关键特性**：
- **异步并发下载**: 使用 `httpx.AsyncClient` + `asyncio.gather()` 原生并发，HTTP/2 多路复用使同域源共享单条 TLS 连接
- **重试机制**: 最多 3 次重试，递增超时（35s → 50s → 65s），适配大型规则文件
- **哈希记录**: 每个源下载后计算 SHA256 写入元数据；当前每次均全量下载，哈希用于排查/审计，不做增量拉取
- **元数据记录**: 保存每次抓取的时间戳、状态、文件哈希

**命令行使用**:
```bash
python -m scripts.fetch_rules
```

### 4.3 合并脚本 (`scripts/merge_rules.py`)

> **注意**: 合并结果摘要由 `merge_all` 统一写入 `config/summary.json`（关键数据同时打印至控制台 / CI 日志）。

**类**: `RuleMerger`

**核心逻辑**：
1. 读取系统临时目录中的 `fetch_meta.json` 获取成功抓取的规则文件
2. 读取 `config/default.header` 获取输出模板
3. 加载所有规则文件内容
4. 按语义对规则**分类分组**

**规则分类**（符合 AdGuard/ABP/uBlock 标准）:

规则按以下优先级分类（避免误判）:

| 优先级 | 分类 | 匹配条件 | 示例 |
|--------|------|----------|------|
| 1 | `comment` | 以 `!` 或 `[` 开头 | `! Title: AdBlock Rules` |
| 2 | `exception` | 以 `@@` 开头，或含 `#@#` 元素隐藏例外 | `@@\|\|example.com^\$document` |
| 3 | `regex` | 以 `/` 开头和结尾，含正则特殊字符 | `/\.ads\.example\.com/` |
| 4 | `html_filter` | 含 `#%#`, `#$#`, `#?#`, `scriptlet(` 等 | `example.com#%#//scriptlet(...)` |
| 5 | `element_hide` | 含 `##`（元素隐藏） | `example.com##.ad-banner` |
| 6 | `special` | 选项部分含 `$badfilter`, `$important` 等 | `\|\|ads.com^\$important` |
| 7 | `normal` | 普通域名/路径屏蔽规则 | `\|\|ads.example.com^` |

**分类详细说明**:

- **注释规则**: `!` 开头的注释行或 `[Adblock Plus ...]` 头部声明，直接跳过不存储
- **例外规则**: `@@` 开头的例外规则，或 `#@#` 元素隐藏例外，可能包含其他语法（如 `$elemhide`）
- **正则规则**: Adblock Plus 格式的正则表达式，以 `/` 开头和结尾，支持标志 `i`, `g`, `m`
- **HTML/脚本注入**: AdGuard/uBlock 扩展语法，通过类级别预编译正则一次性扫描（`#%#`、`#$#`、`#?#`、`scriptlet(` 等），替代逐关键词遍历
- **元素隐藏**: 标准元素隐藏规则（`##`）或域限制隐藏（`domain##selector`）
- **特殊参数**: 包含特殊修饰符的规则，如 `$badfilter`（禁用）、`$important`（高优先级）、`$csp=`（内容安全策略）
- **普通屏蔽**: 其余有效的屏蔽规则，如 `\|\|domain^`, `\|http://...`, `*pattern*`

5. **全局去重**: 使用 `Unicode NFKC 规范化` 后，以规则文本自身为唯一键（同一条规则分类结果确定，无需类型前缀）。ASCII 快速路径跳过 99%+ 规则的 NFKC 调用
6. 各组内**按字母排序**后合并输出
7. 替换 `default.header` 模板中的占位符生成最终文件（单次 `format_map` + `SafeDict` 替代多次链式 `replace`）

**命令行使用**:
```bash
python -m scripts.merge_all
```

> 所有 AdBlock 规则（含 `adblock-mo.txt` / `adblock-pc.txt`）均由 `custom_rules` 配置驱动，通过 `merge_custom` 方法产出。

**组合规则合并**（`merge_custom` 方法）：

- 由 `merge_all.py` 统一调用，所有 AdBlock 规则（含核心的 `adblock-mo.txt` / `adblock-pc.txt`）均由此方法产出
- 从 `fetch_meta.json` 读取 `custom_rules` 段（含 `output`、`sources`、可选 `description`）
- 按 ID 查找已抓取的源记录，按 `file` 去重（避免 B 源重复处理）
- 复用 `_do_merge` 通用方法，输出标准 ABP 格式 + 校验和到 `dist/{output}`
- 零额外网络开销，仅读取本地已抓取的 `scripts/*.txt`

### 4.4 AdBlock 输出头部模板 (`config/default.header`)

定义最终 AdBlock 规则文件的描述头部，使用以下占位符：

| 占位符 | 说明 |
|--------|------|
| `{VERSION}` | 版本号（UTC 精确到分钟，如 `202611060527`） |
| `{TIMEUPDATED}` | 更新时间 |
| `{CHECKSUM}` | MD5 + Base64 校验和（ABP 标准，去掉 `=` padding 后 22 字符） |
| `{HOMEPAGE}` | 项目 GitHub 主页 |
| `{LICENSE}` | 许可证声明 |
| `{SOURCE_COUNT}` | 成功抓取的 AdBlock 规则源数量 |
| `{SOURCE_LIST}` | 各源的详细描述列表 |
| `{COMBINED_RULES}` | 合并去重后的规则总数 |
| `{TOTAL_RULES}` | 源规则总数（去重前） |
| `{DUPLICATES}` | 重复规则数量（已移除） |

### 4.5 DNS 规则源配置 (`config/dns_sources.yaml`)

**文件格式**: YAML，`sources` 列表下每项含 `name` 和 `url` 两个字段。

```yaml
# FilterFusion DNS 过滤规则源配置
# 存在即启用，行首 # 注释即禁用

sources:
  - name: AdGuard DNS
    url: https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_15_DnsFilter/filter.txt
  # - name: HaGeZi DNS
  #   url: https://raw.githubusercontent.com/hagezi/dns-blocklists/main/dns-selective.txt
  # - name: StevenBlack Hosts
  #   url: https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts
```

**配置规则**：
- DNS 源仅需 `name` 和 `url`，无 `id` / `category`（DNS 不支持组合规则）
- 存在即启用，行首 `#` 注释即禁用
- URL 必须以 `http` 开头

### 4.6 DNS 规则抓取脚本 (`scripts/fetch_dns_rules.py`)

**类**: `DnsRuleFetcher`

**核心逻辑**：
1. 读取 `config/dns_sources.yaml`，获取所有已启用的 DNS 规则源
2. 对每个源发起异步 HTTP GET 请求下载规则文件（复用 `fetch_rules.py` 的异步抓取逻辑）
3. 计算下载内容的 SHA256 哈希值
4. 保存到 `scripts/` 目录（文件名添加 `dns_` 前缀以区分 AdBlock 规则）
5. 写入元数据到系统临时目录（`dns_fetch_meta.json`；每次抓取开始作废旧记录，写完以临时文件 + 原子替换落盘）

**关键特性**：
- 复用 `httpx.AsyncClient` + `asyncio.gather()` 异步并发下载
- 重试机制：最多 3 次重试，递增超时
- 文件名添加 `dns_` 前缀，避免与 AdBlock 规则文件冲突

**命令行使用**:
```bash
python -m scripts.fetch_dns_rules
```

### 4.7 DNS 规则合并脚本 (`scripts/merge_dns_rules.py`)

**类**: `DnsRuleMerger`

**核心逻辑**：
1. 读取系统临时目录中的 `dns_fetch_meta.json` 获取成功抓取的 DNS 规则文件（元数据缺失或损坏时跳过本次 DNS 合并并保留上次产物，不中断 AdBlock 管道）
2. 读取 `config/dns.header` 获取输出模板
3. 加载所有 DNS 规则文件内容；非 ASCII 规则做 Unicode NFKC 规范化（与 AdBlock 管道一致）
4. 去重：例外规则（`@@` 开头）和普通规则

**DNS 规则合并特点**：
- DNS 规则是 AdBlock 规则的子集，不支持元素隐藏、HTML 过滤等浏览器专属语法
- 不需要复杂的规则分类逻辑，主要是域名去重
- 不需要 ABP 校验和计算
- 输出格式：按例外规则、普通规则分组即可

5. 去重：使用集合（set）数据结构，O(1) 查找
6. 输出到 `dist/dns-blocklist.txt`（不再生成日期快照归档）
7. 输出摘要到控制台（CI 日志可查看）

**命令行使用**:
```bash
python -m scripts.merge_dns_rules
```

### 4.8 DNS 输出头部模板 (`config/dns.header`)

定义最终 DNS 规则文件的描述头部，使用以下占位符：

| 占位符 | 说明 |
|--------|------|
| `{VERSION}` | 版本号（UTC 精确到分钟，如 `202611060527`） |
| `{TIMEUPDATED}` | 更新时间 |
| `{HOMEPAGE}` | 项目 GitHub 主页 |
| `{LICENSE}` | 许可证声明 |
| `{SOURCE_COUNT}` | 成功抓取的 DNS 规则源数量 |
| `{SOURCE_LIST}` | 各源的详细描述列表 |
| `{TOTAL_RULES}` | 源规则总数（去重前） |
| `{DUPLICATES}` | 重复规则数量（已移除） |

**注意**：DNS 规则头部模板不包含 `[Adblock Plus 2.0]` 声明和 `{CHECKSUM}` 占位符（DNS 规则不需要 ABP 校验和）。

---

## 5. 工作流程

### 5.1 本地使用

#### 一键抓取所有规则（推荐）

```bash
# 统一入口：单进程并发抓取 AdBlock + DNS 所有规则源
python -m scripts.fetch_all
```

#### 统一合并（推荐）

```bash
# 统一入口：DNS 合并 + AdBlock custom_rules 组合规则
python -m scripts.merge_all
```

**输出文件**：
- `dist/adblock-mo.txt` — 移动端规则（custom_rules 驱动）
- `dist/adblock-pc.txt` — 电脑端规则（custom_rules 驱动）
- `dist/dns-blocklist.txt` — DNS 规则

| 管道 | 抓取 | 合并去重 |
|------|------|---------|
| 🟦 **AdBlock** | `python -m scripts.fetch_all` | `python -m scripts.merge_all`（custom_rules 驱动） |
| 🟪 **DNS** | `python -m scripts.fetch_all` | `python -m scripts.merge_all`（DNS 管道独立） |

**依赖要求**:
- Python 3.14+（CI 锁定 3.14 确保可重现性）
- `httpx[http2]>=0.28.1,<0.29`、`pyyaml>=6.0.3,<7`（`requirements.txt` 与 `pyproject.toml` 两处声明须同步；httpx 为 0.x，锁定上界防破坏性更新）

### 5.2 自动流水线 (GitHub Actions)

项目配置了 2 个自动化工作流：

```mermaid
flowchart TB
    subgraph TRIGGERS["触发条件"]
        T1["⏰ 每日 UTC 0:00"]
        T2["📅 每周日 UTC 2:00<br/>奇数 ISO 周才发布"]
    end

    subgraph WORKFLOWS["GitHub Actions 工作流"]
        W1["daily-update.yaml<br/>(抓取 + 合并 + 部署)"]
        W2["weekly-release.yml"]
    end

    subgraph ACTIONS["执行动作"]
        A1["抓取所有源<br/>合并移动端 + 电脑端 + DNS<br/>清理临时文件+缓存<br/>git commit & push<br/>→ 配置 Pages<br/>→ 上传产物<br/>→ 部署 GitHub Pages"]
        A2["打包 dist/ 为 ZIP<br/>创建 GitHub Release<br/>Tag: YYYY.MM.DD"]
    end

    T1 --> W1 --> A1
    T2 --> W2 --> A2

    style TRIGGERS fill:#fff8e1,stroke:#f9a825
    style WORKFLOWS fill:#e1f5fe,stroke:#0288d1
    style ACTIONS fill:#e8f5e9,stroke:#2e7d32
```

| 工作流 | 触发条件 | 功能说明 |
|--------|----------|----------|
| **daily-update** | 每天 UTC 0:00 定时 + 手动触发 | 抓取 → 合并 → 推送 → 部署 GitHub Pages（单 Job 架构，零 Runner 切换成本） |
| **weekly-release** | 每周日 UTC 2:00 触发（奇数 ISO 周才发布）+ 手动 | 打包 `dist/` 中所有 `*.txt` 为 ZIP → 创建 GitHub Release（每两周一次） |

整个流水线**全自动运行**，无需人工干预。维护者只需确保规则源 URL 有效即可。

**CI 技术细节**：
- **单 Job 架构**: `update-and-deploy` 单个 Job 完成抓取、合并、推送、部署全流程，消除第二个 Runner 冷启动（~30s）和重复 checkout（~10s），预计节省 40-50 秒
- **代码检出**: `actions/checkout@v7.0.0`（`fetch-depth: 1`，仅最新提交，使用 PAT 触发 Pages 部署）
- **包管理**: `astral-sh/setup-uv@v8.2.0` 安装 uv + Python 3.14
- **依赖安装**: `uv venv && uv pip install -r requirements.txt`（轻量级，不构建项目包）
- **并行抓取**: `scripts/run_all.py` 统一入口，单个 `uv run` 在同一个事件循环中用 `asyncio.gather` 并发执行 AdBlock + DNS 抓取，按 URL 去重（B 前缀源只下载一次），消除重复 Python 进程启动开销
- **统一合并**: `scripts/run_all.py` 单进程执行 DNS 合并 + AdBlock custom_rules 组合规则（含核心的 adblock-mo/pc），消除多次进程启动开销
- **条件部署**: 仅当规则文件有变更时（`git diff --cached --quiet` 检测），才执行 Pages 配置、上传产物、部署步骤
- **脚本执行**: `uv run --no-project python -m scripts.run_all`
- **产物完整性校验**: `python -m scripts.validate_dist` 只读检查规则数下限、`! Version`、Checksum 无 padding 且独立复算一致、头部占位符、AdBlock 空行、头部声明规则数与实际行数一致；并与 git HEAD 上一版对比，规则数骤降（低于基线 50%）时阻止部署（有意精简源配置可设 `FF_SKIP_BASELINE=1` 跳过基线单项）
- **缓存刷新**: 部署成功后调用 Cloudflare `purge_cache`（需配置 `CF_ZONE_ID` / `CF_API_TOKEN`；未配置则自动跳过）
- **缓存**: uv 缓存 + GitHub Actions cache 双重加速
- **运行后清理**: 提交前自动删除 `scripts/` 中的临时 `.txt` 文件和 `__pycache__` 字节码缓存
- **Permissions**: 顶层配置 `contents: write` + `pages: write` + `id-token: write`（原分散在两个 Job）
- **Concurrency**: 两个工作流共用 `group: repo-write, cancel-in-progress: false`（串行排队，避免同时改 main）

---

## 6. 输出产物

### AdBlock 规则

#### 移动端 - `dist/adblock-mo.txt`
- 最终合并去重后的移动端主规则文件
- 兼容 Adblock Plus 语法（同时支持 uBlock Origin / AdGuard 扩展语法）
- 按分类组织：例外规则 → HTML/脚本过滤 → 正则 → 特殊参数 → 普通屏蔽

#### 电脑端 - `dist/adblock-pc.txt`
- 最终合并去重后的电脑端主规则文件
- 包含 AdGuard Base / EasyList 等桌面端规则
- 格式同上（兼容 ABP / uBlock / AdGuard）

> **注意**: 不再生成日期快照归档文件。如需历史版本，可通过 git 历史获取。

#### AdBlock 合并摘要
> 写入 `config/summary.json`。合并统计信息（规则数、去重数、耗时、各源明细）同时打印至 CI 控制台日志。

### 组合规则

#### `dist/*.txt`（全部由 `config/sources.yaml` 的 `custom_rules` 段驱动）
- 所有 AdBlock 产出文件（含核心的 `adblock-mo.txt` / `adblock-pc.txt`）均由 `custom_rules` 配置定义
- 在 `sources.yaml` 中按 ID 引用已抓取的源，指定输出文件名和可选描述
- CI 运行时自动合并去重，输出标准 ABP 格式 + 校验和
- 复用 default.header 模板，零额外网络开销
- 新增规则只需编辑 `custom_rules` 段，无需修改代码

### DNS 过滤规则

#### `dist/dns-blocklist.txt`
- 最终合并去重后的 DNS 过滤规则主文件
- 兼容 AdGuard DNS 过滤语法
- 按分类组织：例外规则 → 普通 DNS 过滤规则

> **注意**: 不再生成日期快照归档文件。

#### DNS 合并摘要
> 写入 `config/dns_summary.json`。DNS 合并统计信息同时打印至 CI 控制台日志。

---

## 7. 部署与订阅

### 自定义域名
通过 `CNAME` 文件配置自定义域名，指向项目的 GitHub Pages 站点。

### 订阅地址

#### 🟦 AdBlock 规则（浏览器广告拦截）

**每个代码块内 3 行为同一规则的不同 CDN 源，任选其一复制即可**（推荐第一行 jsDelivr）：

**📱 移动端（Mobile）**

```text
https://fastly.jsdelivr.net/gh/Chaniug/FilterFusion@main/dist/adblock-mo.txt
https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-mo.txt
https://gh.llkk.cc/https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-mo.txt
```

**🖥️ 电脑端（PC）**

```text
https://fastly.jsdelivr.net/gh/Chaniug/FilterFusion@main/dist/adblock-pc.txt
https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-pc.txt
https://gh.llkk.cc/https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-pc.txt
```

> 📌 三行依次为：jsDelivr CDN（中国大陆推荐）/ GitHub Raw（全球）/ gh.llkk.cc（备用）

#### 🟪 DNS 过滤规则（网络级广告拦截）

- **jsDelivr CDN**（中国大陆推荐）
  ```text
  https://fastly.jsdelivr.net/gh/Chaniug/FilterFusion@main/dist/dns-blocklist.txt
  ```
- **GitHub Raw**（全球）
  ```text
  https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/dns-blocklist.txt
  ```
- **gh.llkk.cc 加速**（备用）
  ```text
  https://gh.llkk.cc/https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/dns-blocklist.txt
  ```

> 📌 三行依次为：jsDelivr CDN（中国大陆推荐）/ GitHub Raw（全球）/ gh.llkk.cc（备用）

---

## 8. 维护与自定义

### 添加新 AdBlock 规则源

编辑 `config/sources.yaml`，在 `sources` 列表下新增一项：

```yaml
sources:
  - name: 你的规则源名称
    category: mo                 # mo=手机端 / pc=电脑端 / bo=两端共用（也兼容全称 mobile/pc/both）
    url: https://example.com/filter.txt
    id: m4                       # 唯一短编号，被 custom_rules 按 ID 引用
```

### 添加自定义组合规则

编辑 `config/sources.yaml`，在 `custom_rules` 段下新增一项，按 ID 引用已抓取的源：

```yaml
custom_rules:
  - output: exten.txt              # 输出到 dist/exten.txt
    description: 我的自定义规则     # 可选，规则描述（不填则自动生成）
    sources: [m1, m2, b1]          # 引用 sources 中定义的 ID
```

### 添加新 DNS 规则源

编辑 `config/dns_sources.yaml`，在 `sources` 列表下新增一项：

```yaml
sources:
  - name: 你的 DNS 规则源名称
    url: https://example.com/dns-filter.txt
```

**格式要求**:
- AdBlock 源使用 YAML 格式，每项含 `name` / `category` / `url` / `id` 四个字段
- `category`: `mo`（手机端）、`pc`（电脑端）、`bo`（两端共用，同 URL 只下载一次），也兼容旧全称 `mobile` / `pc` / `both`
- URL 必须以 `http` 开头
- 名称可包含中文、英文、数字和空格
- AdBlock 规则源支持 Adblock Plus、uBlock Origin、AdGuard 等主流格式
- DNS 规则源支持 AdGuard DNS 过滤语法、Hosts 格式等

### 禁用规则源

在对应行前面加 `#` 即可禁用，无需删除：

```txt
# P|AdGuard Chinese|https://...（已禁用）
```

要重新启用，去掉行首的 `#` 即可。

### 修改输出头部

编辑 `config/default.header`，可使用占位符动态注入信息。

### 调整清理策略

> **注意**: 不再生成日期快照文件，`daily-update.yaml` 已移除"清理旧的规则文件"步骤。
> 提交前仍会自动清理 `scripts/` 中的临时 `.txt` 文件和 `__pycache__` 字节码缓存。

---

## 9. 技术细节

### 去重算法

```mermaid
flowchart TD
    INPUT["输入规则列表<br/>(多条规则)"] --> LOOP["遍历每条规则"]
    LOOP --> STRIP["strip() 去除首尾空白"]
    STRIP --> ASCII{"isascii()？"}
    ASCII -->|是<br/>99%+ 规则| SKIP["跳过 NFKC<br/>(零开销)"]
    ASCII -->|否<br/>含中文等| NFKC["Unicode NFKC<br/>兼容性规范化"]
    SKIP --> SET{"规则已在<br/>seen 集合中？"}
    NFKC --> SET
    SET -->|否| ADD["加入 seen<br/>追加到结果"]
    SET -->|是| SKIP_DUP["⏭️ 跳过<br/>(重复规则)"]
    ADD --> NEXT{"还有规则？"}
    SKIP_DUP --> NEXT
    NEXT -->|是| LOOP
    NEXT -->|否| OUTPUT["✅ 输出去重结果"]

    style ASCII fill:#fff9c4,stroke:#f9a825
    style SKIP fill:#e8f5e9,stroke:#43a047
    style NFKC fill:#fff3e0,stroke:#f57c00
    style SKIP_DUP fill:#f5f5f5,stroke:#bdbdbd,color:#9e9e9e
    style OUTPUT fill:#e3f2fd,stroke:#1976d2
```

> **优化要点**: 绝大多数规则为纯 ASCII，`str.isascii()` 直接跳过昂贵的 NFKC 规范化调用。仅非 ASCII 字符的规则（如含中文注释的源）才触发 NFKC。NFKC 确保视觉等价但 Unicode 不同的规则被正确识别为重复——例如全角字母会转换为半角后再比较。

### 规则分类判断

规则按以下优先级分类（符合 AdGuard/ABP/uBlock 标准）:

```mermaid
flowchart TD
    START["输入一条规则"] --> strip["strip() 清理空白"]
    strip --> C1{"以 ! 或 [ 开头？"}
    C1 -->|是| COMMENT["🗑️ 注释<br/>跳过不存储"]
    C1 -->|否| C2{"以 @@ 开头\n或含 #@#？"}
    C2 -->|是| EXCEPTION["🔓 例外规则<br/>白名单/放行"]
    C2 -->|否| C3{"以 / 开头结尾<br/>含正则特殊字符？"}
    C3 -->|是| REGEX["🔍 正则规则<br/>支持 i/g/m 标志"]
    C3 -->|否| C4{"含 #%# / #$# / scriptlet( 等？"}
    C4 -->|是| HTML["⚡ HTML/脚本注入<br/>AdGuard/uBlock 扩展"]
    C4 -->|否| C5{"含 ##？"}
    C5 -->|是| HIDE["👁️ 元素隐藏<br/>## 选择器"]
    C5 -->|否| C6{"选项部分含<br/>badfilter/important/csp=？"}
    C6 -->|是| SPECIAL["⚠️ 特殊参数<br/>badfilter/important/csp="]
    C6 -->|否| NORMAL["✅ 普通屏蔽<br/>||domain^ 等"]

    style COMMENT fill:#f5f5f5,stroke:#9e9e9e,color:#757575
    style EXCEPTION fill:#e8f5e9,stroke:#4caf50
    style REGEX fill:#fff3e0,stroke:#ff9800
    style HTML fill:#fce4ec,stroke:#e91e63
    style HIDE fill:#e3f2fd,stroke:#2196f3
    style SPECIAL fill:#f3e5f5,stroke:#9c27b0
    style NORMAL fill:#e0f2f1,stroke:#00897b
```

| 分类 | 优先级 | 判断逻辑 |
|------|--------|----------|
| 注释 | 1 (最高) | 以 `!` 或 `[` 开头 |
| 例外 | 2 | 以 `@@` 开头，或含 `#@#` 元素隐藏例外（例外规则可能包含其他语法） |
| 正则 | 3 | 以 `/` 开头且不以 `//` 开头，末尾存在另一个 `/`，且最后一个 `/` 之后的标志仅含 `i`/`g`/`m` 或为空；否则归为普通规则 |
| HTML过滤 | 4 | 包含 `#%#`, `#$#`, `#?#`, `#+js(`, `scriptlet(` 等 AdGuard/uBlock 扩展语法 |
| 元素隐藏 | 5 | 包含 `##`（元素隐藏规则） |
| 特殊 | 6 | 选项部分（`$` 之后）含 `badfilter`, `important`, `csp=` 等修饰符 |
| 普通 | 7 (最低) | 其余有效的屏蔽规则 |

**注意事项**:
- 分类优先级避免误判（如 `@@` 例外规则可能包含 `$elemhide`，应优先识别为例外）
- 正则规则以首尾 `/` + 合法标志（i/g/m）判定，避免误判普通路径（如 `/ads.html`）
- HTML 过滤规则使用预编译正则一次性扫描，必须在元素隐藏之前判断（如 `#%#` 不是元素隐藏）
- 特殊参数判断限定在选项部分（`$` 之后），避免误判规则路径

### 文件哈希校验

- 每个源下载后计算 **SHA256** 哈希，存入系统临时目录的 `fetch_meta.json`（下次抓取开始作废并原子替换）
- 当前每次均全量下载，哈希用于排查/审计，不做增量拉取
- 最终 AdBlock 文件按 ABP 规范计算 **MD5 + Base64** 校验和写入 `! Checksum:`（去掉 padding），DNS 文件不含校验和
- 产物中不含空行，以兼容 AdGuard TS / Rust 两种 checksum 实现
- `validate_dist` 会独立复算 checksum 并与声明值比对，同时核对头部规则计数与实际行数一致

### 产物完整性校验（`scripts/validate_dist.py`）

只读校验三个核心产物，任一失败即退出码 1 阻止部署：

- 基础：文件存在非空、规则数下限（1000）、`! Version` 为 12 位、无未替换占位符
- AdBlock：首行 `[Adblock Plus 2.0]`、Checksum 无 padding 且独立复算一致、无空行、头部 `Combined rules` 与实际规则行数一致
- DNS：头部 `Blocked domains` 与实际规则行数一致，允许分组空行
- 基线骤降：与 `git HEAD` 中上一版同名产物对比，规则数低于基线 50% 时判失败（疑似部分源抓取失败）；有意精简源配置时可设环境变量 `FF_SKIP_BASELINE=1` 跳过该项（非 git 环境自动跳过）

### 安全性

- 脚本仅执行 HTTP GET 下载和本地文件读写，无系统调用
- 不执行或 eval 任何下载的规则内容
- 抓取超时 + 重试机制避免无限等待

---

> **项目主页**: [https://github.com/Chaniug/FilterFusion](https://github.com/Chaniug/FilterFusion)
>
> **许可证**: MIT License (Copyright © 2025 Chaniug)
