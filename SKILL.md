---
name: active-etf-holdings-monitor
version: "0.1.0"
display_name: 主动ETF持仓监控
display_name_en: Active ETF Holdings Monitor
description: 监控境内主动管理型 ETF（如首批 18 只 581000/158900 系列）的持仓与行情变化，生成当日 HTML 监控简报（浅底研报风、ECharts 图表、红涨绿跌、来源时点标注）。当用户要求主动 ETF 持仓监控、PCF 申赎清单仓位跟踪、每日涨跌对比简报，或提到具体主动 ETF 代码（581xxx/1589xx）的持仓/仓位/重仓股监控时使用本技能。
description_zh: 监控境内主动管理型 ETF（如首批 18 只 581000/158900 系列）的持仓与行情变化，生成当日 HTML 监控简报（浅底研报风、ECharts 图表、红涨绿跌、来源与数据日期标注）。当用户要求主动 ETF 持仓监控、PCF 申赎清单仓位跟踪、每日涨跌对比简报，或提到具体主动 ETF 代码（581xxx/1589xx）的持仓/仓位/重仓股监控时使用本技能。
description_en: Monitor holdings and price changes of China's actively managed ETFs (e.g. the first 18 funds in the 581000/158900 series) and generate a daily HTML monitoring brief (light research-report style, ECharts charts, Chinese red-up/green-down convention, source and timestamp annotations). Use when the user asks for active ETF holdings monitoring, PCF creation/redemption basket position tracking, daily price-change comparison briefs, or mentions specific active ETF codes (581xxx/1589xx) with holdings, position or top-holdings monitoring.
agent_created: true
---

# 主动 ETF 持仓监控简报

## 用途

把主动管理型 ETF 的每日 PCF 持仓、仓位、重仓股与行情涨跌，做成一份可直接交付的浅底深字研报风 HTML 简报。固化了取数降级路径、PCF 时点/口径陷阱、图表形式（经多次反馈定稿）、ECharts 内联与交付前校验流程。

## 工作流

### 第 0 步：交易日判断

先确认报告日是否为 A 股交易日。周末、法定节假日、临时休市 → 直接输出「今日休市，无新增 PCF 持仓数据」并结束，**不生成报告**。

### 第 1 步：取数

按 `references/data-sources.md` 的优先级逐级降级：

1. 用户已连接的金融类 MCP / 行情源（含 `workbuddy-finance-skill`）；
2. `domain_search` 检索公告与媒体；
3. `WebSearch` 兜底交叉核验，标注媒体名 + 日期。

关键规则：任何字段缺失写「未披露/未取得」，不编造；媒体/研报来源标「非一手来源/需核实原文」；所有关键数据带来源 + 数据日期（YYYY-MM-DD）。先读 `references/data-sources.md` 的 PCF 口径要点，避免时点错位与权重分母混淆。

### 第 2 步：生成 HTML

复制 `assets/report_template.html` 到目标路径 `active-etf-monitor/daily/holdings_YYYY-MM-DD.html`（目录不存在先创建），按模板内 `REPLACE` 标记替换：

- 全部数据数组：`funds`（标的与仓位）、`holdings`（前十大）、`churnData`/`scaleData`/`indData`/`countData`（辅助图表）、`quotesByDate` 逐日行情（每个新交易日追加一个 key，下拉会自动倒序显示、默认最新）。**所有图表数据必须是全局共享数组**，以便 `runDataAudit()` 全量校验；不得埋在图表函数局部变量里；
- `currentQuoteDate` 与标题中的报告日；
- 正文里写死的日期、数字、结论文字与来源清单。

章节顺序、图表类型、红涨绿跌、日期下拉等约定见 `references/report-conventions.md`。替换时保留模板的 CSS、JS 函数与 `<!-- ECHARTS_INLINE -->` 标记。

### 第 3 步：内联 ECharts

```
python3 scripts/inline_echarts.py <report.html>
```

将内置 `assets/echarts.min.js` 注入标记处，消除外链 CDN 依赖（预览环境常无法访问 jsdelivr，外链会导致图表全空）。

### 第 4 步：交付前校验

```
python3 scripts/validate_report.py <report.html>
```

检查内联 JS 语法（`node --check`）、DOM id 引用、无外链 script、免责声明。必须通过。建议再用本机 Chrome + playwright 实测各图表渲染（canvas 与 `echarts.getInstanceByDom` 非空、无 console/pageerror、截图确认红涨绿跌与标签完整）。

### 第 5 步：交付

调用 `present_files` 交付 HTML；自动化任务另需 `send_automation_result` 给出自包含摘要。

## 监控要点清单

1. 当日最新股票仓位及相较上一交易日 / 上市公告书的变化幅度；
2. 前十大重仓股权重调整（新进、退出、升降），关注共识龙头（宁德时代、美的集团、贵州茅台、银行股）与风格主线（算力链、红利）；
3. 持股数量与估算持仓规模变化；
4. 数据口径提示：PCF 篮子估算为近似值，实际以定期报告为准。

## 资源

- `assets/report_template.html`：带 `REPLACE` 标记的 HTML 骨架（CSS + 图表函数 + 数据数组）
- `assets/echarts.min.js`：内置 ECharts 5，供内联使用
- `scripts/inline_echarts.py`：注入内置库
- `scripts/validate_report.py`：交付前语法与引用校验
- `references/data-sources.md`：取数优先级、PCF 口径、字段规范
- `references/report-conventions.md`：章节顺序、图表形式、颜色、校验与免责声明
