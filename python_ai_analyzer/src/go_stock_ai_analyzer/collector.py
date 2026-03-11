from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from .clients import HTTPClient
from .config import CollectorConfig


class GoStockDataCollector:
    """Collect major data domains exposed by go-stock backend."""

    def __init__(self, config: CollectorConfig | None = None):
        self.config = config or CollectorConfig()
        self.http = HTTPClient(timeout=self.config.timeout, user_agent=self.config.ua)

    def load_local_stock_basics(self) -> dict[str, list[dict[str, Any]]]:
        root = self.config.project_root
        mapping = {
            "cn": root / "build/stock_basic.json",
            "hk": root / "build/stock_base_info_hk.json",
            "us": root / "build/stock_base_info_us.json",
        }
        result: dict[str, list[dict[str, Any]]] = {}
        for market, file in mapping.items():
            result[market] = json.loads(file.read_text(encoding="utf-8")) if file.exists() else []
        return result

    def get_realtime_quote_sina(self, symbol: str) -> dict[str, Any]:
        text = self.http.get_text(
            f"http://hq.sinajs.cn/list={symbol}",
            headers={"Referer": "https://finance.sina.com.cn/"},
            encoding="gbk",
        )
        parts = re.findall(r'="(.*)";', text)
        fields = parts[0].split(",") if parts else []
        return {
            "symbol": symbol,
            "raw": text.strip(),
            "name": fields[0] if fields else "",
            "price": fields[3] if len(fields) > 3 else None,
            "date": fields[-3] if len(fields) > 3 else None,
            "time": fields[-2] if len(fields) > 2 else None,
        }

    def get_kline_sina(self, symbol: str, scale: int = 240, datalen: int = 120) -> list[dict[str, Any]]:
        return self.http.get_json(
            "https://quotes.sina.cn/cn/api/json_v2.php/CN_MarketDataService.getKLineData",
            headers={"Referer": "https://finance.sina.com.cn/"},
            params={"symbol": symbol, "scale": scale, "ma": 5, "datalen": datalen},
        )

    def get_minute_line_qq(self, symbol: str) -> dict[str, Any]:
        return self.http.get_json("https://web.ifzq.gtimg.cn/appstock/app/minute/query", params={"code": symbol})

    def get_global_indexes(self) -> dict[str, Any]:
        return self.http.get_json(
            "https://push2.eastmoney.com/api/qt/ulist.np/get",
            params={
                "fltt": 2,
                "invt": 2,
                "fields": "f12,f14,f2,f3",
                "secids": "1.000001,0.399001,0.399006,100.DJIA,100.NDX,100.SPX",
            },
        )

    def get_industry_rank(self, size: int = 30) -> dict[str, Any]:
        return self.http.get_json(
            "https://push2.eastmoney.com/api/qt/clist/get",
            params={
                "pn": 1,
                "pz": size,
                "po": 1,
                "np": 1,
                "fltt": 2,
                "invt": 2,
                "fid": "f3",
                "fs": "m:90+t:2",
                "fields": "f12,f14,f2,f3,f62,f184",
            },
        )

    def get_money_rank(self, size: int = 30) -> dict[str, Any]:
        return self.http.get_json(
            "https://push2.eastmoney.com/api/qt/clist/get",
            params={
                "pn": 1,
                "pz": size,
                "po": 1,
                "np": 1,
                "fltt": 2,
                "invt": 2,
                "fid": "f62",
                "fs": "m:0+t:6,m:0+t:13,m:1+t:2,m:1+t:23",
                "fields": "f12,f14,f2,f3,f62,f184",
            },
        )

    def get_stock_money_trend(self, secid: str, days: int = 10) -> dict[str, Any]:
        return self.http.get_json(
            "https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get",
            params={
                "lmt": days,
                "klt": 101,
                "secid": secid,
                "fields1": "f1,f2,f3,f7",
                "fields2": "f51,f52,f53,f54,f55",
            },
        )

    def get_hot_stock(self, size: int = 30, market_type: str = "xq_a") -> dict[str, Any]:
        return self.http.get_json(
            "https://xueqiu.com/service/v5/stock/hot_stock/list",
            headers={"Referer": "https://xueqiu.com/hq"},
            params={"size": size, "_type": 11, "type": market_type},
        )

    def get_hot_topic(self) -> dict[str, Any]:
        return self.http.get_json("https://emappdata.eastmoney.com/stockrank/getAllCurrHottheme")

    def get_telegraph_cls(self) -> dict[str, Any]:
        return self.http.get_json("https://www.cls.cn/v1/telegraph/list", params={"app": "CailianpressWeb"})

    def get_news_sina_7x24(self, size: int = 30) -> dict[str, Any]:
        return self.http.get_json(
            "https://zhibo.sina.com.cn/api/zhibo/feed",
            params={"page": 1, "page_size": size, "zhibo_id": 152},
        )

    def get_stock_notice(self, secid: str, size: int = 20) -> dict[str, Any]:
        return self.http.get_json(
            "https://np-anotice-stock.eastmoney.com/api/security/ann",
            params={"sr": -1, "page_size": size, "page_index": 1, "stock_list": secid},
        )

    def get_stock_research_report(self, code: str, size: int = 20) -> dict[str, Any]:
        return self.http.get_json(
            "https://reportapi.eastmoney.com/report/list",
            params={"code": code, "pageSize": size, "pageNo": 1},
        )

    def get_calendar_invest(self, year_month: str) -> dict[str, Any]:
        return self.http.get_json(
            "https://datacenter-web.eastmoney.com/api/data/v1/get",
            params={
                "sortColumns": "TRADE_DATE",
                "sortTypes": "-1",
                "pageSize": 200,
                "pageNumber": 1,
                "reportName": "RPTA_WEB_ZGXSRL",
                "columns": "ALL",
                "filter": f"(TRADE_DATE>='{year_month}-01')",
            },
        )

    def get_fund_all(self) -> str:
        return self.http.get_text("https://fund.eastmoney.com/allfund.html")

    def collect_all(self, symbols: list[str], secids: list[str]) -> dict[str, Any]:
        now = datetime.now()
        quote = {s: self._safe_call(self.get_realtime_quote_sina, s) for s in symbols}
        kline = {s: self._safe_call(self.get_kline_sina, s) for s in symbols}
        minute = {s: self._safe_call(self.get_minute_line_qq, s) for s in symbols}
        money_trend = {s: self._safe_call(self.get_stock_money_trend, s) for s in secids}

        return {
            "timestamp": now.isoformat(),
            "stock_basics": self.load_local_stock_basics(),
            "realtime_quote": quote,
            "kline": kline,
            "minute_line": minute,
            "global_indexes": self._safe_call(self.get_global_indexes),
            "industry_rank": self._safe_call(self.get_industry_rank),
            "money_rank": self._safe_call(self.get_money_rank),
            "hot_stock": self._safe_call(self.get_hot_stock),
            "hot_topic": self._safe_call(self.get_hot_topic),
            "telegraph_cls": self._safe_call(self.get_telegraph_cls),
            "news_sina_7x24": self._safe_call(self.get_news_sina_7x24),
            "fund_all_page": self._safe_call(self.get_fund_all),
            "stock_notice": {s: self._safe_call(self.get_stock_notice, s) for s in secids},
            "stock_research": {s: self._safe_call(self.get_stock_research_report, s.split(".")[-1]) for s in secids},
            "invest_calendar": self._safe_call(self.get_calendar_invest, now.strftime("%Y-%m")),
            "stock_money_trend": money_trend,
        }

    @staticmethod
    def _safe_call(fn, *args):
        try:
            return fn(*args)
        except Exception as exc:
            return {"error": str(exc)}


def save_snapshot(data: dict[str, Any], output: str | Path) -> Path:
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return out
