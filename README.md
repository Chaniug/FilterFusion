<img src="https://github.com/Chaniug/FilterFusion/raw/main/assets/preview.png" alt="项目预览" />

<h1 align="center">FilterFusion</h1>
<p align="center">
  <em>多源广告过滤规则的自动聚合引擎 — 抓取 · 去重 · 融合 · 分发，一气呵成</em>
</p>
<p align="center">
  <a href="https://github.com/Chaniug/FilterFusion/stargazers">
    <img src="https://img.shields.io/github/stars/Chaniug/FilterFusion?style=social" alt="Stars" />
  </a>
  <a href="https://github.com/Chaniug/FilterFusion/releases">
    <img src="https://img.shields.io/github/v/release/Chaniug/FilterFusion?display_name=tag&color=brightgreen" alt="Release" />
  </a>
  <img src="https://img.shields.io/github/last-commit/Chaniug/FilterFusion?color=success" alt="Last Commit" />
  <img src="https://img.shields.io/badge/python-%3E%3D3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14+" />
  <a href="./LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-blue" alt="License" />
  </a>
</p>

**中文** | **[English](./README_EN.md)**

---

## 目录

- [关于](#关于)
- [规则订阅地址](#规则订阅地址)
- [系统要求](#系统要求)
- [快速开始](#快速开始)
- [工作原理](#工作原理)
- [使用指南](#使用指南)
- [应用场景](#应用场景)
- [常见问题](#常见问题)
- [如何参与](#如何参与)
- [许可证](#许可证)
- [联系方式](#联系方式)

## 关于

FilterFusion 是一个自动聚合和融合多源广告过滤规则的工具集。它帮你**抓取主流规则源 → 去重合并 → 输出标准格式**，彻底告别手动维护自定义规则列表。

### VS 为什么选择 FilterFusion？

<p align="center">
  <table>
    <tr>
      <th align="center">对比维度</th>
      <th align="center">😰 手动维护</th>
      <th align="center">✨ FilterFusion</th>
    </tr>
    <tr>
      <td>多源聚合</td>
      <td align="center">逐个打开、复制粘贴</td>
      <td align="center"><b>自动并发抓取</b></td>
    </tr>
    <tr>
      <td>规则去重</td>
      <td align="center">肉眼比对、手动删除</td>
      <td align="center"><b>Unicode NFKC 算法自动去重</b></td>
    </tr>
    <tr>
      <td>规则分类</td>
      <td align="center">手动整理</td>
      <td align="center"><b>按 ABP 标准 7 级自动分类</b></td>
    </tr>
    <tr>
      <td>持续更新</td>
      <td align="center">想起来才更新</td>
      <td align="center"><b>GitHub Actions 每日自动</b></td>
    </tr>
    <tr>
      <td>分发部署</td>
      <td align="center">手动上传</td>
      <td align="center"><b>多 CDN 自动分发（jsDelivr / GitHub Raw）</b></td>
    </tr>
    <tr>
      <td>元数据统计</td>
      <td align="center">无</td>
      <td align="center"><b>自动输出控制台摘要</b></td>
    </tr>
  </table>
</p>

### ✨ 核心亮点

<div align="center">

| 🚀 极致性能 | 🎨 高度可定制 | ⚡ 一键自动化 | 🔄 双管道并行 |
|:---:|:---:|:---:|:---:|
| 异步并发 + 预编译正则，大规模规则秒级处理 | 自由配置规则源、模板和输出格式 | 一条命令完成抓取、合并、发布全流程 | AdBlock 浏览器拦截 + DNS 网络级拦截独立运行 |

</div>

> 💡 **一句话总结**：FilterFusion = 自动抓取 + 智能去重 + 标准输出 + 每日更新，让你专注规则质量，而不是重复劳动。

### 🆚 与直接订阅上游列表相比

FilterFusion 不是把别人的列表换个链接，而是在上游之上多做了一层「融合 + 质检」：

- **一次订阅覆盖双端** — AdGuard Mobile / Extra / Mobilestandard、中文规则与自维护 AdSuper 统一合并，手机端、电脑端各用一条链接即可
- **去重更彻底** — Unicode NFKC 规范化后按规则文本全局去重，避免多源叠加造成的体积膨胀与重复命中
- **分类而非堆叠** — 按 ABP 语义分为例外 / 元素隐藏 / HTML 注入 / 正则 / 特殊参数 / 普通屏蔽，输出结构稳定可读
- **产物可验证** — 每次更新自动校验规则数下限与 Checksum（无 padding、无空行，兼容 AdGuard TS / Rust 两种实现），异常即阻断发布
- **双管道同源** — AdBlock 与 DNS 规则每日 UTC 自动抓取，另有每两周一次的离线快照（Releases）

> 上游列表本身也值得直接订阅；如果你想要「一条链接覆盖多源、且经过统一去重与校验」的省心方案，FilterFusion 就是为此而做的。

## 规则订阅地址

将对应链接导入你的广告拦截工具即可。**每个地址为独立代码块，点击右上角复制按钮即可复制单个地址**（推荐第一条；不同网络环境下各条可达性不同，**若某条不通请直接换下一条**）：

### 🟦 AdBlock 规则（浏览器广告拦截）

**📱 移动端（Mobile）**

```text
https://fastly.jsdelivr.net/gh/Chaniug/FilterFusion@main/dist/adblock-mo.txt
```
```text
https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-mo.txt
```
```text
https://gh.llkk.cc/https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-mo.txt
```

**🖥️ 电脑端（PC）**

```text
https://fastly.jsdelivr.net/gh/Chaniug/FilterFusion@main/dist/adblock-pc.txt
```
```text
https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-pc.txt
```
```text
https://gh.llkk.cc/https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/adblock-pc.txt
```

> 📌 三条依次为：**jsDelivr CDN（推荐，`fastly` 节点）/ GitHub Raw（全球）/ gh.llkk.cc（备用）**。三者可达性因网络环境而异，**某条导入失败请直接换下一条重试**。

### 🟪 DNS 过滤规则（网络级广告拦截）

```text
https://fastly.jsdelivr.net/gh/Chaniug/FilterFusion@main/dist/dns-blocklist.txt
```
```text
https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/dns-blocklist.txt
```
```text
https://gh.llkk.cc/https://raw.githubusercontent.com/Chaniug/FilterFusion/main/dist/dns-blocklist.txt
```

> 📌 三条依次为：**jsDelivr CDN（推荐，`fastly` 节点）/ GitHub Raw（全球）/ gh.llkk.cc（备用）**。三者可达性因网络环境而异，**某条导入失败请直接换下一条重试**。

### 📋 规则反馈

<p align="center">
  <a href="https://github.com/Chaniug/AdSuper/issues/new?labels=%E8%A7%84%E5%88%99%E5%8F%8D%E9%A6%88&template=rule_report.yml" style="text-decoration:none;">
    <img src="https://img.shields.io/badge/规则反馈&建议-点此前往@Chaniug/AdSuper-ff69b4?logo=github" alt="前往 AdSuper 反馈规则" />
  </a>
</p>

如需反馈**误拦截、漏拦截**或希望补充的新规则，请前往我们的子项目 [**@Chaniug/AdSuper**](https://github.com/Chaniug/AdSuper) 提交规则 Issue，我们会及时处理！

---

## 系统要求

### 最低配置

| 项目 | 要求 |
|------|------|
| 🐍 **Python** | 3.14+ |
| 💻 **操作系统** | Windows / macOS / Linux |
| 🌐 **网络** | 需要互联网连接以抓取规则源 |
| 📦 **依赖** | `httpx[http2]>=0.28.1,<0.29`、`pyyaml>=6.0.3,<7` |

```bash
# 检查 Python 版本
python --version
```

## 快速开始

### 1. 克隆项目
```bash
git clone https://github.com/Chaniug/FilterFusion.git
cd FilterFusion
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 抓取并合并规则

| 管道 | 抓取 | 合并去重 |
|------|------|---------|
| 🟦 **AdBlock (Mobile)** | `python -m scripts.fetch_rules` | `python -m scripts.merge_all` |
| 🟦 **AdBlock (PC)** | `python -m scripts.fetch_rules` | `python -m scripts.merge_all` |
| 🟪 **DNS** | `python -m scripts.fetch_dns_rules` | `python -m scripts.merge_dns_rules` |

> 💡 **一键完成**：`python -m scripts.run_all`（CI 使用的入口，单进程抓取 + 合并）。
> 生成后可用 `python -m scripts.validate_dist` 校验产物完整性（规则数、Checksum、头部字段）。

### 4. 使用生成的规则
- 生成的规则文件位于 `dist/` 目录
- 直接导入到支持自定义规则的广告拦截工具中

---

## 工作原理

FilterFusion 的工作流程分为四个阶段，由两条独立管道并行运行。

<details>
<summary>点击查看详细工作流程图和技术细节</summary>

```mermaid
flowchart LR
    subgraph PIPE["两条独立管道"]
        direction TB
        subgraph AD["AdBlock 管道"]
            A1["📋 配置<br/>sources.yaml"] --> A2["⬇️ 抓取<br/>fetch_rules.py"]
            A2 --> A3["🔀 合并<br/>merge_all.py → merge_custom<br/>按 custom_rules 配置驱动"]
            A3 --> A4a["📤 输出<br/>adblock-mo.txt"]
            A3 --> A4b["📤 输出<br/>adblock-pc.txt"]
            A3 --> A4c["📤 输出<br/>自定义.txt"]
        end
        subgraph DNS["DNS 管道"]
            D1["📋 配置<br/>dns_sources.yaml"] --> D2["⬇️ 抓取<br/>fetch_dns_rules.py"]
            D2 --> D3["🔀 合并<br/>merge_dns_rules.py"]
            D3 --> D4["📤 输出<br/>dns-blocklist.txt"]
        end
    end
    A4a --> CDN["jsDelivr + GitHub Raw<br/>多 CDN 全球分发"]
    A4b --> CDN
    A4c --> CDN
    D4 --> CDN

    style AD fill:#ebf5ff,stroke:#2196f3
    style DNS fill:#f3e5f5,stroke:#9c27b0
    style CDN fill:#e8f5e9,stroke:#4caf50
```

**规则格式**: Adblock Plus（ABP）/ uBlock Origin / EasyList / 兼容 ABP 的格式均支持。

```
||example.com^                  # 域名屏蔽
example.com##.ad-banner         # 元素隐藏
@@||whitelist.com^$document     # 白名单放行
```

### 规则分类体系

合并引擎（`merge_rules.py`）会把每条规则识别为以下 7 种语义类型之一，并按类型分组输出（注释类不写入产物）：

| 类型 | 识别特征 | 示例 |
|------|----------|------|
| 💬 注释 | `!` 或 `[Adblock Plus]` 开头 | `! Title: ...` |
| 🟠 例外/白名单 | `@@` 开头，或 `#@#` 元素隐藏例外 | `@@\|\|trusted.com^$document` |
| 🔴 正则规则 | `/pattern/flags` 形式 | `/ads\.example\.com/` |
| 🟣 HTML/脚本注入 | `#%#`、`#@%#`、`#?`、scriptlet 等 | `example.com#%#//script:inject(...)` |
| 🟡 元素隐藏 | 含 `##` | `example.com##.ad-banner` |
| 🔵 特殊参数 | `$` 后带 `badfilter`/`important`/`third-party` 等 | `\|\|ad.com^$important` |
| 🟢 普通屏蔽 | 其余（域名/网络屏蔽） | `\|\|doubleclick.net^` |

> 实际输出分为 6 组（注释除外）：例外、元素隐藏、HTML/脚本注入、正则、特殊参数、普通屏蔽。DNS 规则由独立的 `merge_dns_rules.py` 管道处理，不在此列。
</details>

---

## 使用指南

### **配置规则源**

编辑 `config/sources.yaml`（AdBlock）或 `config/dns_sources.yaml`（DNS），YAML 格式，GitHub 网页编辑有语法高亮。

<details>
<summary>点击查看详细配置说明和 YAML 示例</summary>

```yaml
# config/sources.yaml — AdBlock 规则源
# category: mo(手机端) / pc(电脑端) / bo(两端共用，同 URL 只下载一次)
#   也兼容旧全称 mobile / pc / both；YAML 对大小写敏感，建议全小写
# 存在即启用，行首 # 注释即禁用
# 给源写说明：在某个源上方加一行 # 注释即可（脚本忽略，仅给人看）
sources:
  # AdGuard 官方移动端过滤规则
  - name: AdGuard Mobile
    category: mo
    url: https://raw.githubusercontent.com/.../filter.txt
    id: m1

  # AdGuard 中文广告过滤规则（两端共用）
  - name: AdGuard Chinese
    category: bo
    url: https://raw.githubusercontent.com/.../filter.txt
    id: b1

# 组合规则（custom_rules）— 按 ID 引用源，合并去重后输出到 dist/
#   output      : 输出文件名（保存到 dist/ 目录下，可自定义）
#   sources     : 引用上方 sources 里定义的 id 列表（按 id 引用源来组合产出文件）
#   description : 可选，规则文件的描述文本（会写入输出文件开头作为注释，不填则自动生成）
custom_rules:
  # 核心规则（文件名保持不变，订阅链接无需修改）
  - output: adblock-mo.txt
    description: FilterFusion - Ad blocking rules (Mobile)
    sources: [m1, m2, m3, b1, b2]

  - output: adblock-pc.txt
    description: FilterFusion - Ad blocking rules (PC)
    sources: [p1, b1, b2]

  # 示例：新增自定义规则（取消注释即可启用）
  # - output: exten.txt           # 输出文件名（可自定义，如 my-rules.txt）
  #   description: 我的自定义规则  # 可选，不填则自动生成
  #   sources: [m1, b1]          # 引用哪些源（填 id 列表），合并去重后输出到 exten.txt
```

```yaml
# config/dns_sources.yaml — DNS 规则源
sources:
  - name: AdGuard DNS
    url: https://raw.githubusercontent.com/.../filter.txt
  # - name: HaGeZi DNS
  #   url: https://...
```

**配置说明**：

- **AdBlock 源**（`sources` 段）：需 `name`、`category`、`url`、`id` 四个字段
  - `id` 是唯一短编号（如 `m1`、`b1`、`p1`），被 `custom_rules` 引用
  - `category: bo` 的源同 URL 只下载一次，自动分发给 mo 和 pc
  - `mo`=手机端 / `pc`=电脑端 / `bo`=两端共用（也兼容全称 `mobile`/`pc`/`both`）

- **组合规则**（`custom_rules` 段）：定义所有 AdBlock 产出文件
  - `output`：输出文件名（保存到 `dist/` 目录下，可自定义，如 `exten.txt`、`my-rules.txt`）
  - `sources`：引用 `sources` 里定义的 `id` 列表（如 `[m1, b1]` 表示合并 `m1` 和 `b1` 两个源）
  - `description`：可选，规则文件的描述文本（会写入输出文件开头作为注释，不填则自动生成）
  - **新增自定义规则**：取消注释「示例：新增自定义规则」下的示例行，修改 `output`、`sources`、`description` 即可

- **DNS 源**（`config/dns_sources.yaml`）：仅需 `name` 和 `url`，不支持组合规则
</details>

### **抓取规则**

```bash
python -m scripts.fetch_rules        # 抓取所有 AdBlock 规则源（异步并发）
python -m scripts.fetch_dns_rules    # 抓取所有 DNS 规则源（异步并发）
```

异步并发下载所有源，验证格式并缓存到 `scripts/`。

### **合并去重**

```bash
python -m scripts.merge_all        # AdBlock 规则
python -m scripts.merge_dns_rules    # DNS 规则
```

自动分类 → NFKC 规范化去重 → 输出到 `dist/`。

### **导入工具**

**AdBlock**（uBlock Origin / AdGuard / Brave 等）：打开扩展设置 → Filter lists → 粘贴订阅链接 → 导入。

**DNS**（AdGuard Home / Pi-hole / Clash 等）：管理界面 → DNS blocklists → 添加订阅链接。

### 导入失败？三步自查

订阅地址在不同网络环境下的可达性可能完全不同，遇到导入报错时请按顺序排查：

**① 换地址**：把上方三条地址**挨个试一遍**。同一条地址在不同网络下结果可能相反——能成功下载的那条就是好地址。

**② 看文件头**：用浏览器打开该地址，确认第 2 行形如：

```text
! Checksum: <22 位字符，不带 = 号>
```

其值**不能以 `=` 结尾**（AdGuard 规范要求无 Base64 padding）。若看到以 `==` 结尾的值，说明命中了 CDN 旧缓存，等待缓存过期（通常 1 小时内）或先换一条地址。

**③ 查 DNS**：若**浏览器能打开、拦截工具却打不开**，通常是 DNS 解析问题（此类订阅域名在国内易被污染）。可尝试更换系统 DNS（如 `223.5.5.5`、`119.29.29.29`），或在拦截工具中配置上游代理。

> 💡 排查口诀：**先换地址 → 再看文件头 → 最后查 DNS**。

### 兼容工具速览

<details>
<summary>点击查看支持的工具列表</summary>

| 工具 | 平台 | AdBlock 规则 | DNS 规则 |
|------|------|:---:|:---:|
| uBlock Origin | 浏览器扩展 | ✅ | ❌ |
| AdGuard 浏览器扩展 | 浏览器扩展 | ✅ | ❌ |
| Brave 内置拦截 | 浏览器 | ✅ | ❌ |
| AdGuard Home | DNS 服务器 | ❌ | ✅ |
| Pi-hole | DNS 服务器 | ❌ | ✅ |
|  AdGuard for Windows/Mac | 桌面客户端 | ✅ | ✅ |
| Clash / Sing-Box / Surge | 代理客户端 | ❌ | ✅ |
</details>

## 应用场景

FilterFusion 的两条管道覆盖从浏览器到网络层的全链路过滤需求：

```mermaid
flowchart LR
    subgraph S1["🎯 个人使用"]
        P1["构建个人规则库"] --> P2["每日自动更新"]
    end
    subgraph S2["🏢 企业部署"]
        E1["内网 DNS 拦截"] --> E2["统一分发到全设备"]
    end
    subgraph S3["👪 家长控制"]
        F1["专用过滤规则"] --> F2["屏蔽不良内容"]
    end
    subgraph S4["🛠️ 工具集成"]
        D1["API 获取规则"] --> D2["嵌入自有产品"]
    end

    style S1 fill:#e3f2fd,stroke:#1976d2
    style S2 fill:#e8f5e9,stroke:#388e3c
    style S3 fill:#fff3e0,stroke:#f57c00
    style S4 fill:#fce4ec,stroke:#c62828
```

## 常见问题

<details>
<summary>点击查看常见问题解答（共 7 个）</summary>

### Q1: 多久更新一次规则？

规则本身**每日自动更新**：GitHub Actions 每天自动运行抓取与合并流程，`dist/` 下的规则文件始终保持最新，**通过上方订阅链接获取即可，无需关注版本**。

此外，项目**每两周**发布一次带版本号的离线快照（[Releases](../../releases)），内含 `weekly-rules.zip`，适合离线部署、内网环境或批量导入场景。若你需要本地自行生成规则，执行 `python -m scripts.run_all` 即可。

### Q2: 如何自定义规则源？

编辑 `config/sources.yaml`（AdBlock）或 `config/dns_sources.yaml`（DNS），YAML 格式：

```yaml
# AdBlock 源（需 name / category / url / id）
sources:
  - name: 你的规则名
    category: mo          # mo=手机端 / pc=电脑端 / bo=两端共用（也兼容全称）
    url: https://example.com/filter.txt
    id: m1
  # - name: 不需要的源
  #   category: mo
  #   url: https://example.com/other.txt  （行首 # 注释即禁用）
  #   id: m2
```

规则源 URL 必须返回可直链访问的纯文本规则文件（ABP/uBlock/AdGuard 格式）。

### Q3: 支持哪些格式？不生效怎么办？

支持 Adblock Plus（ABP）、uBlock Origin、EasyList 等兼容格式。

规则导入后不生效的常见原因：格式不兼容、工具对规则数量有限制、缓存未刷新。大多数工具支持多个规则列表同时使用——建议保留官方规则为基础，添加 FilterFusion 作为补充。

### Q4: 生成的规则文件在哪里？

| 文件 | 类型 | 说明 |
|------|:---:|------|
| `dist/adblock-mo.txt` | AdBlock | 移动端合并规则，**订阅推荐用此链接** |
| `dist/adblock-pc.txt` | AdBlock | PC 端合并规则 |
| `dist/dns-blocklist.txt` | DNS | 最新合并 DNS 规则，**订阅推荐用此链接** |

### Q5: 规则文件多大？性能如何？

文件大小通常 3–8 MB（随规则源数量变化，当前约 4–7 MB），现代浏览器和 DNS 工具均可轻松处理。建议定期检查文件大小，移除不需要的源。

### Q6: 发现误拦截或漏拦截怎么办？

前往 [AdSuper 项目](https://github.com/Chaniug/AdSuper) 提交 Issue，描述具体网址和拦截情况，我们会及时处理并更新规则。

### Q7: 为什么每日更新工作流使用 `secrets.PAT`？

因为 GitHub Actions 默认的 `GITHUB_TOKEN` 触发的推送**不会触发其他工作流**（包括 Pages 部署）。为了让规则文件更新后自动重新部署 GitHub Pages，`daily-update.yaml` 使用 Personal Access Token（PAT）进行检出和推送（PAT 触发的推送会触发后续工作流）。

如果你要 Fork 本项目自行部署，需要在仓库 **Settings → Secrets and variables → Actions** 中创建名为 `PAT` 的 Secret，并确保该 Token 至少拥有当前仓库的 `contents:write` 权限。

</details>

---

## 如何参与

<p align="center">
  <img src="https://contrib.rocks/image?repo=Chaniug/FilterFusion" alt="Contributors" />
</p>

[![Chaniug's github activity graph](https://github-readme-activity-graph.vercel.app/graph?username=Chaniug&theme=github-compact)](https://github.com/Ashutosh00710/github-readme-activity-graph)

<p align="center">
  <a href="https://github.com/Chaniug/FilterFusion/stargazers">
    <img src="https://img.shields.io/github/stars/Chaniug/FilterFusion?style=social" alt="Stars" />
  </a>
  <a href="https://github.com/Chaniug/FilterFusion/fork">
    <img src="https://img.shields.io/github/forks/Chaniug/FilterFusion?style=social" alt="Forks" />
  </a>
  <a href="https://github.com/Chaniug/FilterFusion/issues">
    <img src="https://img.shields.io/github/issues/Chaniug/FilterFusion?color=yellow" alt="Issues" />
  </a>
  <a href="https://github.com/Chaniug/FilterFusion/pulls">
    <img src="https://img.shields.io/github/issues-pr/Chaniug/FilterFusion?color=blue" alt="PRs" />
  </a>
  <a href="https://github.com/Chaniug/FilterFusion/discussions">
    <img src="https://img.shields.io/badge/Discussions-blueviolet?logo=github" alt="Discussions" />
  </a>
</p>

### 支持项目

- 点亮 [Star](https://github.com/Chaniug/FilterFusion/stargazers) 支持项目
- [Fork](https://github.com/Chaniug/FilterFusion/fork) 项目参与开发
- 分享给更多人使用

### 参与开发

- 通过 [Issue](https://github.com/Chaniug/FilterFusion/issues) 反馈问题和建议
- 提交 [Pull Request](https://github.com/Chaniug/FilterFusion/pulls) 贡献代码
- 在 [Discussions](https://github.com/Chaniug/FilterFusion/discussions) 区分享想法

### 贡献流程

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 许可证

本项目采用 **MIT License** 开源协议。允许自由使用、修改、分发（含商业用途），仅需保留原始许可证和版权声明。详见 [LICENSE](./LICENSE) 文件。

## 联系方式

- **GitHub**: [@Chaniug](https://github.com/Chaniug)
- **Issues**: [FilterFusion Issues](https://github.com/Chaniug/FilterFusion/issues)
- **Discussions**: [FilterFusion Discussions](https://github.com/Chaniug/FilterFusion/discussions)

---

<p align="center">
  <img src="https://github.githubassets.com/images/icons/emoji/unicode/1f984.png" height="28" />
  <img src="https://github.githubassets.com/images/icons/emoji/unicode/1f680.png" height="28" />
  <img src="https://github.githubassets.com/images/icons/emoji/unicode/2764.png" height="28" />
  <img src="https://github.githubassets.com/images/icons/emoji/unicode/1f431.png" height="28" />
</p>

<p align="center">
  <b>喜欢这个项目？请点个 Star ⭐ 来支持我们！</b>
</p>
