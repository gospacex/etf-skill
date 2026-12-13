# 报告结构与图表约定

## 输出位置与命名

写入工作目录 `active-etf-monitor/daily/holdings_YYYY-MM-DD.html`，目录不存在先创建。浅底深字研报风，首屏结论先行。

## 章节顺序（结论先行，验收殿后）

标题区 → **首屏结论 TL;DR**（紧跟标题，结论先行）→ **口径提示 notice** → 正文 → 免责声明。

正文顺序：

1. **各主动 ETF 每日涨跌对比**：交易日涨跌幅折线图 + 日期下拉（默认最新交易日）+ 图/表切换 + 交投活跃度双轴图 + 结构要点
2. **股票仓位**：横向条形图（上市公告书 vs 最新），图/表切换
3. **前十大重仓股权重调整**：基金下拉选择 + 两期席位逐项对照（新进红、退出绿删除线）
4. **共识龙头与风格主线**：估算市值 TOP20 + 行业占比 + 风格拆解表
5. **持股数量与估算规模**：横向条形图（只数）
6. **数据口径与来源清单**：口径提示 + 来源清单
7. **数据验收**：26 项验收表放末尾附录位置，PASS 徽章置于 h2 标题右侧，表格套 `.tblwrap` 滚动容器并压缩行距，紧跟其后为免责声明

排版要点：TL;DR 必须在正文之前（不可被章节挤到后面）；数据验收不可夹在正文章节中间；验收表空说明以「—」显示，避免出现「缺:」这类空拼接残留。

## A 股颜色约定（强制）

- 涨 = 红 `C_UP = '#c0392b'`
- 跌 = 绿 `C_DOWN = '#1e8449'`
- 平 = 灰 `'#95a3b0'`
- 强调色 `C_ACC = '#1f4e79'`，浅色基线 `C_LIGHT`，正文 `C_INK`

## 图表形式约定（经用户多次反馈定稿）

- **仓位图**：横向条形图（`yAxis.category` = 简称+代码，`xAxis.value` = 仓位%），cats/p16/p20 需 `reverse()` 使清单首只显示在顶部；容器高 660px。**禁止**用纵向图 + 底部旋转标签（行名对不上、太乱）。
- **涨跌对比图**：折线图，`xAxis.value` = 涨跌幅（min -2 / max 2），`yAxis.category` = 18 只 ETF 简称+代码，按涨幅降序；每个点 `itemStyle.color` 按红涨/绿跌/灰平着色，带 `markLine` 0 轴。**不要**用柱状图。
- **行名完整显示**：横向图 `grid.left` 需足够大（约 210），`axisLabel` 不要用 `overflow:'truncate'`（会截断）。
- **日期下拉**：用 `<select id="dateTabs" onchange="switchQuoteDate(this.value)">`，选项由 `dateKeys()` 生成并**倒序排列（最新日期在前）**，`initDateTabs()` 里设 `box.value = currentQuoteDate`，默认最新交易日（当前日期不在数据中时回退到 `ks[0]`）。切换历史日期时 `switchQuoteDate()` 须同步更新标题、折线图、明细表、交投图（跟随 `currentQuoteDate`，先 dispose 再 init）与验收面板。`chartTurnover()` 标题文字随日期更新。
- **数据验收面板（覆盖全部数据集）**：`#auditCard` + `runDataAudit()` 在加载与切换日期时自动执行。所有图表数据必须提升为**全局共享数组**供验收读取，不得埋在函数局部变量里：`funds`、`holdings`、`churnData`、`scaleData`、`indData`、`countData`、`quotesByDate`。检查项包括：
  1. 标准标的 18 只、代码清单一致、无重复；
  2. 仓位 0–100%（null 视为未取得，不计失败）；
  3. `holdings`：记录数 18、18 只基金齐全、每只前十大 10 席（old 为 null 表示未取得，允许）、权重 0–100%、期内无重复股票；
  4. `churnData`：三数组等长、计数 0–18 整数、名称无重复；
  5. `scaleData`：三数组等长、市值正数、配置数 0–18、市值降序、名称无重复；
  6. `indData`：占比字段合法、合计 ≈100%（容差 0.5）；
  7. `countData`：两数组等长、标签内代码在标准清单、只数为整数；
  8. 跨数据集一致性：18 个代码在 holdings 与每个交易日行情中都存在；
  9. 日期格式 YYYY-MM-DD、非周末、倒序；逐日行情 18 只/代码一致/数值合理（price>0、|chg|≤20、0≤amp≤20、amt≥0）/无占位零值。
  结果以 PASS/FAIL 表格展示（红 FAIL、绿 PASS），任何 FAIL 须回取数环节核实。新增检查项一律加进该函数，模板已内置。
- **标签与柱子一一对应（强制）**：横向/纵向类目图的类目标签直接由数据生成（如 `names.push(q.name + '\n' + q.code)` 作为 `xAxis.data`），**禁止**用 `axisLabel.formatter` + 外部数组索引 `arr[idx]` 反推名称——索引漂移会导致基金名与柱子错位、代码张冠李戴。改完需用 ECharts `getOption()` 逐项比对类目标签与数据数组。
- **`old:null` 防御**：`renderHoldings()` 中凡访问 `rec.old.length` 前必须判 `rec.old !== null`（158908/158909 的 11-16 前十大未取得），否则切换基金时抛异常。
- **图/表切换**：`toggleView(prefix, showChart)` / `toggleQuote(show)` 控制 `.hide` 类与 tab 的 `.on` 类。

## ECharts 内联（强制）

预览环境常无法访问 jsdelivr CDN，外链会导致图表全空。**始终**用 `scripts/inline_echarts.py` 将 `assets/echarts.min.js` 内联进 HTML，不得使用 `<script src="https://...echarts...">`。

## 交付前校验（强制）

运行 `scripts/validate_report.py <report.html>`：内联 JS `node --check`、DOM id 引用、无外链 script、免责声明齐全。通过后建议再用无头浏览器（本机 Chrome + playwright）实测：各图表容器存在 canvas 且 `echarts.getInstanceByDom` 非空、无 console/pageerror、截图确认红涨绿跌与标签完整。

## 免责声明（逐字附于文末）

> 以上内容基于公开数据和量化分析，仅供参考，不构成投资建议。市场有风险，投资需谨慎。任何投资决策应结合个人风险承受能力、资金状况和投资目标独立判断，必要时咨询持牌专业机构。过往表现不预示未来收益。
