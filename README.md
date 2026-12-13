# 主动 ETF 持仓监控（Active ETF Holdings Monitor）

> 面向境内主动管理型 ETF 的每日持仓与行情监控技能。自动采集 PCF 申赎清单、仓位、前十大重仓股与行情数据，生成一份可直接交付的浅底研报风 HTML 监控简报——含 ECharts 图表、红涨绿跌、来源与数据日期标注、26 项数据验收。

[![version](https://img.shields.io/badge/version-0.1.0-1f4e79)](#版本)
[![license](https://img.shields.io/badge/license-MIT-1f4e79)](#许可)

## 目录

- [项目简介](#项目简介)
- [核心特性](#核心特性)
- [适用场景](#适用场景)
- [目录结构](#目录结构)
- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [工作流](#工作流)
- [脚本工具](#脚本工具)
- [数据口径与约定](#数据口径与约定)
- [质量保障](#质量保障)
- [版本](#版本)
- [贡献](#贡献)
- [许可](#许可)
- [免责声明](#免责声明)

## 项目简介

首批境内主动管理型 ETF（如 581000、158900 系列，共 18 只）上市后，其每日 PCF（申购赎回清单）持仓、股票仓位、前十大重仓股与行情涨跌是跟踪主动管理策略的重要抓手。本项目将其固化为一套可复用的技能（Skill）：

- **取数有优先级**：金融 MCP / 行情源 → domain_search → WebSearch 兜底，逐级降级、交叉核验；
- **口径有纪律**：固化 PCF 时点错位、权重分母差异、无仓位字段等易错点，杜绝臆造数字；
- **报告有规范**：浅底深字研报风、ECharts 内联、红涨绿跌、结论先行、来源逐条标注；
- **交付有校验**：内联 JS 语法、DOM 引用、外链检查、免责声明与 26 项数据验收全部通过方可交付。

## 核心特性

| 能力 | 说明 |
| --- | --- |
| 📊 多维图表 | 涨跌对比折线、仓位横向条形、前十大权重调整对照、市值 TOP20、行业占比、持股只数等 |
| 🗓️ 日期下拉 | 逐日行情累积，历史日期可切换，默认展示最新交易日，图表/明细表联动更新 |
| ✅ 数据验收 | 内置 26 项验收，覆盖标的清单、仓位区间、重仓股席位、跨数据集一致性、日期格式等 |
| 🎨 研报视觉 | 浅底深字、红涨绿跌（A 股约定）、结论先行 TL;DR、口径提示与免责声明 |
| 📦 零外部依赖 | ECharts 5 内置并内联，消除 CDN 依赖，预览环境离线可用 |
| 🔍 取数降级 | 结构化行情 → 公告检索 → 媒体核验，逐级降级且全程标注来源与数据日期 |

## 适用场景

- 监控首批主动管理型 ETF 的每日 PCF 持仓与仓位变化；
- 跟踪前十大重仓股的席位进出与权重升降；
- 输出当日涨跌对比、交投活跃度、风格主线简报；
- 对具体主动 ETF 代码（581xxx / 1589xx）做持仓、仓位、重仓股监控。

当用户要求「主动 ETF 持仓监控」「PCF 申赎清单仓位跟踪」「每日涨跌对比简报」，或提到具体主动 ETF 代码的持仓/仓位/重仓股监控时，使用本技能。

## 目录结构

```
etf-skill/
├── SKILL.md                      # 技能定义（frontmatter + 工作流 + 监控要点）
├── README.md                     # 本文件
├── assets/
│   ├── report_template.html      # 带 REPLACE 标记的 HTML 骨架（CSS + 图表函数 + 数据数组）
│   └── echarts.min.js            # 内置 ECharts 5，供内联使用
├── scripts/
│   ├── inline_echarts.py         # 将内置 ECharts 注入报告 HTML
│   └── validate_report.py        # 交付前语法与引用校验
└── references/
    ├── data-sources.md           # 取数优先级、PCF 口径、字段规范
    └── report-conventions.md     # 章节顺序、图表形式、颜色、校验与免责声明
```

## 环境要求

- **Python 3**（仅标准库，无第三方依赖）
- **Node.js**（`validate_report.py` 使用 `node --check` 校验内联 JS 语法）
- 推荐：本机 Chrome + Playwright，用于交付前图表渲染实测

## 快速开始

本技能面向 Claude Code（或兼容的 Agent 运行时）使用。将本仓库放入技能目录（如 `~/.claude/skills/etf-skill`，或作为插件技能加载），即可通过自然语言触发：

> 帮我做今天的主动 ETF 持仓监控简报

Agent 将按 [工作流](#工作流) 自动完成取数、生成、内联、校验与交付，最终产出：

```
<工作目录>/active-etf-monitor/daily/holdings_YYYY-MM-DD.html
```

该 HTML 自包含、可离线打开，图表与验收面板随文件一同交付。

## 工作流

### 第 0 步：交易日判断

先确认报告日是否为 A 股交易日。周末、法定节假日、临时休市 → 直接输出「今日休市，无新增 PCF 持仓数据」并结束，**不生成报告**。

### 第 1 步：取数

按 `references/data-sources.md` 的优先级逐级降级：

1. 用户已连接的金融类 MCP / 行情源（含 `workbuddy-finance-skill`）；
2. `domain_search` 检索交易所公告与主流财经媒体；
3. `WebSearch` 兜底交叉核验关键数字，标注媒体名 + 日期。

关键规则：任何字段缺失写「未披露/未取得」，不编造；媒体/研报来源标「非一手来源/需核实原文」；所有关键数据带来源 + 数据日期（YYYY-MM-DD）。

### 第 2 步：生成 HTML

复制 `assets/report_template.html` 到目标路径，按模板内 `REPLACE` 标记替换数据数组（`funds`、`holdings`、`churnData`、`scaleData`、`indData`、`countData`、`quotesByDate`）及正文日期、数字、结论与来源清单。所有图表数据必须为**全局共享数组**，供 `runDataAudit()` 全量校验。章节顺序、图表形式、颜色约定见 `references/report-conventions.md`。

### 第 3 步：内联 ECharts

```bash
python3 scripts/inline_echarts.py <report.html>
```

将内置 `assets/echarts.min.js` 注入 `<!-- ECHARTS_INLINE -->` 标记处，消除外链 CDN 依赖（预览环境常无法访问 CDN，外链会导致图表全空）。

### 第 4 步：交付前校验

```bash
python3 scripts/validate_report.py <report.html>
```

检查内联 JS 语法（`node --check`）、DOM id 引用、无外链 script、免责声明。必须通过。建议再用本机 Chrome + Playwright 实测各图表渲染（canvas 存在且 `echarts.getInstanceByDom` 非空、无 console/pageerror、截图确认红涨绿跌与标签完整）。

### 第 5 步：交付

交付 HTML 文件；自动化任务另需给出自包含摘要（含当日结论、关键变化、数据来源与验收结果）。

## 脚本工具

两个脚本均为纯 Python 标准库实现，无第三方依赖。

### `scripts/inline_echarts.py`

将内置 ECharts 注入报告 HTML，替换 `<!-- ECHARTS_INLINE -->` 标记。

```bash
python3 scripts/inline_echarts.py <report.html> [--asset /path/to/echarts.min.js]
```

### `scripts/validate_report.py`

交付前校验，任一检查不通过即以非零退出码失败：

1. 每个内联 `<script>` 通过 `node --check` 语法检查；
2. 每个 `getElementById('x')` 目标在 HTML 中存在对应 `id="x"`；
3. 无外部 CDN `<script src>` 残留（ECharts 必须内联）；
4. 必备免责声明文本存在。

```bash
python3 scripts/validate_report.py <report.html> [--no-node]
```

## 数据口径与约定

### 取数纪律

- **时点错位**：交易日 T 盘前披露的 PCF，基于 T-1 日终组合编制，对应 T-1 收盘快照，不是 T 日实时持仓。
- **无仓位字段**：PCF 只列组合证券及数量/权重，不含「股票仓位（占净值比）」字段；仓位来自上市交易公告书 / 提示性公告及媒体转述，须注明出处。
- **权重分母不同**：上市公告书权重 = 占基金净值比；PCF 权重 = 最小申赎单位篮子内占比。席位进出比权重升降更可靠。
- **近似性提示**：PCF 是一级市场最小申赎单位对应的股票篮子，据此估算的持仓数量/权重为近似值，实际以定期报告为准。此句必须出现在报告中。
- **缺失不臆造**：任何字段缺失写「未披露/未取得」；媒体/研报来源统一标注「非一手来源/需核实原文」。

### 每只基金标准字段

`funds` 数组逐只包含：`code`（标准代码）、`short`（中文简称）、`p16`（上市公告书仓位%）、`p20`（最新仓位%）、`holds`（前十大名单及权重）、`cnt`（PCF 清单股票只数，缺失写 null）。

`quotesByDate` 按交易日组织，每日一组：`code`、`name`、`price`、`chg`（涨跌幅%）、`amp`（振幅%）、`amt`（成交额亿元）。

### A 股颜色约定

- 涨 = 红 `#c0392b`
- 跌 = 绿 `#1e8449`
- 平 = 灰 `#95a3b0`
- 强调色 `#1f4e79`

## 质量保障

- **26 项数据验收**：报告内置 `runDataAudit()`，覆盖标准标的清单、代码一致性、仓位区间、重仓股席位、跨数据集一致性、日期格式与逐日行情合理性，结果以 PASS/FAIL 表格展示。任何 FAIL 须回到取数环节核实。
- **交付前强制校验**：`validate_report.py` 必须通过，否则不予交付。
- **渲染实测**：建议无头浏览器实测各图表容器存在 canvas、`echarts.getInstanceByDom` 非空、无控制台错误，并截图确认红涨绿跌与标签完整。

## 版本

| 版本 | 日期 | 说明 |
| --- | --- | --- |
| 0.1.0 | 2026-12-13 | 首个版本：固化取数降级路径、PCF 口径、研报风模板、ECharts 内联与交付前校验流程 |

## 贡献

欢迎通过 Issue 与 Pull Request 贡献改进。提交前请确保：

1. `scripts/validate_report.py` 对生成的示例报告校验通过；
2. 新增图表数据仍为全局共享数组，纳入 `runDataAudit()` 验收；
3. 更新 `SKILL.md` 的 version 字段并在 README 版本表登记。

## 许可

[MIT License](LICENSE)

## 免责声明

以上内容基于公开数据和量化分析，仅供参考，不构成投资建议。市场有风险，投资需谨慎。任何投资决策应结合个人风险承受能力、资金状况和投资目标独立判断，必要时咨询持牌专业机构。过往表现不预示未来收益。
