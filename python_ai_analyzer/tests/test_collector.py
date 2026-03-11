from go_stock_ai_analyzer.collector import GoStockDataCollector


def test_load_local_stock_basics():
    c = GoStockDataCollector()
    data = c.load_local_stock_basics()
    assert set(data.keys()) == {"cn", "hk", "us"}
    assert isinstance(data["cn"], list)
