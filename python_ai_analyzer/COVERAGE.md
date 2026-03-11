# go-stock 数据能力覆盖核查

> 基准：`frontend/wailsjs/go/main/App.d.ts` 暴露的方法。

## 结论（当前版本）
- **不是 100% 全量覆盖**。  
  主要已覆盖的是“市场数据采集 + AI分析”主干能力；
  尚未覆盖本地桌面行为/配置管理/分组管理/钉钉推送等非采集核心能力。
- 若目标是“抓取型数据能力”，当前已补齐并接近完整（行情、K线、分时、资金、新闻/电报、研报、公告、热点、日历、基金列表页、股票基础库、AI分析）。

## 已覆盖（Python 子项目）
- GetStockList（通过本地基础库加载）
- GetStockKLine / GetStockCommonKLine
- GetStockMinutePriceLineData
- GlobalStockIndexes
- GetIndustryRank / GetIndustryMoneyRankSina（行业资金以东财行业排行近似）
- GetMoneyRankSina
- GetStockMoneyTrendByDay
- GetTelegraphList / ReFleshTelegraphList（CLS + Sina 快讯）
- HotStock / HotTopic
- StockNotice
- StockResearchReport
- InvestCalendarTimeLine（东财投资日历）
- 基础基金数据入口（allfund 页面）
- AI 分析（OpenAI 兼容）

## 未覆盖或不建议在 Python 采集项目覆盖
- Follow / UnFollow / Group / Cost / Alarm / DingDing / ExportConfig / UpdateConfig 等桌面端状态管理能力
- Wails 事件推送、定时器、系统托盘、窗口主题等 GUI 生命周期能力
- 情绪分析（本地词典算法可后续移植）

## 多轮对话能力
- 本次已在 Python 侧新增 `ChatSession`：支持保存历史消息并在每轮请求时携带上下文，实现真正多轮对话。
