

def test_monthly_cap_counts_only_this_month(tmp_path, monkeypatch):
    import json
    from modules.costs import CostLedger, BudgetExceeded, ledger_month_total
    g = tmp_path / "global.jsonl"
    g.write_text(json.dumps({"call_id": "old", "status": "pending", "time": "2020-01-05T00:00:00+00:00",
                             "estimate_usd": 50.0}) + "\n")
    monkeypatch.setenv("HO_MONTHLY_CAP", "5")
    led = CostLedger(str(tmp_path / "ep"), global_path=str(g))
    assert led.month_cap == 5.0
    cid = led.begin("openai", "img", 3.0)
    led.finish(cid, 3.0, actual=3.0)
    assert abs(ledger_month_total(str(g)) - 3.0) < 1e-9
    import pytest
    with pytest.raises(BudgetExceeded):
        led.begin("openai", "img", 2.5)
