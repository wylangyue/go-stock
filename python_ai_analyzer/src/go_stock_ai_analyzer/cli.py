from __future__ import annotations

import argparse
import json
from pathlib import Path

from .ai_analyzer import OpenAICompatibleAnalyzer
from .collector import GoStockDataCollector, save_snapshot


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Collect go-stock data and run AI analysis/chat")
    sub = p.add_subparsers(dest="cmd", required=False)

    collect = sub.add_parser("collect", help="collect snapshot")
    collect.add_argument("--symbols", nargs="+", default=["sh000001", "sz399001"])
    collect.add_argument("--secids", nargs="+", default=["1.600519", "0.000001"])
    collect.add_argument("--output", default="artifacts/snapshot.json")
    collect.add_argument("--analyze", action="store_true")
    collect.add_argument("--question", default="请总结今天市场结构、风险和可关注方向")

    chat = sub.add_parser("chat", help="multi-turn chat based on snapshot")
    chat.add_argument("--snapshot", required=True)
    chat.add_argument("--session", default="artifacts/chat_session.json")
    chat.add_argument("--question", required=True, help="this turn question")
    chat.add_argument("--new", action="store_true", help="start a new session")
    return p


def main() -> None:
    args = build_parser().parse_args()
    cmd = args.cmd or "collect"

    if cmd == "collect":
        collector = GoStockDataCollector()
        snapshot = collector.collect_all(symbols=args.symbols, secids=args.secids)
        path = save_snapshot(snapshot, args.output)
        print(f"snapshot saved: {path}")
        if args.analyze:
            analyzer = OpenAICompatibleAnalyzer()
            report = analyzer.analyze_snapshot(snapshot=snapshot, question=args.question)
            report_path = Path(path).with_suffix(".analysis.md")
            report_path.write_text(report, encoding="utf-8")
            print(f"analysis saved: {report_path}")
        return

    analyzer = OpenAICompatibleAnalyzer()
    snapshot = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))

    if args.new or (not Path(args.session).exists()):
        session, answer = analyzer.new_chat_session(snapshot, args.question)
    else:
        session = analyzer.load_session(args.session)
        answer = analyzer.ask(session, args.question)

    analyzer.save_session(session, args.session)
    print(answer)


if __name__ == "__main__":
    main()
