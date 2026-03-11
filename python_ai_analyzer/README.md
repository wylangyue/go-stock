# go-stock Python 数据采集与AI分析工具（Ubuntu）

这个子项目用于补齐 `go-stock` 的 Python 工作流：
1. 采集 go-stock 的主要数据域（行情、K线、分时、行业/资金排行、新闻电报、研报公告、热点、日历、基金列表页、本地股票基础库）。
2. 把采集结果统一为 JSON 快照。
3. 调用 OpenAI 兼容接口进行 AI 分析。
4. 支持 **多轮对话**（基于快照会话上下文）。

## 1. Ubuntu 环境准备

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

## 2. 安装

```bash
cd python_ai_analyzer
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
```

## 3. 采集（可选附带单次分析）

```bash
go-stock-ai collect --symbols sh000001 sz399001 --secids 1.600519 0.000001 --output artifacts/snapshot.json

go-stock-ai collect --analyze --question "请总结市场结构、风险和机会"
```

## 4. 多轮对话

```bash
export OPENAI_API_KEY="你的key"
export OPENAI_BASE_URL="https://api.openai.com/v1"
export OPENAI_MODEL="gpt-4o-mini"

# 第1轮：创建会话
go-stock-ai chat --snapshot artifacts/snapshot.json --session artifacts/chat.json --new --question "先总结今天市场"

# 第2轮：继续追问（自动带历史）
go-stock-ai chat --snapshot artifacts/snapshot.json --session artifacts/chat.json --question "你刚才提到的风险里，哪个最需要明天开盘前验证？"
```

## 5. 覆盖核查
请查看：`COVERAGE.md`
