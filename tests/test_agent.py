"""The channel agent's learning loop and scout, offline (a fake YouTube; no network, no keys)."""
from datetime import date, datetime, timezone

import pytest

from modules.agent import insights, scout
from modules.agent.youtube import NotConnected, YouTube


class FakeYT:
    def __init__(self):
        self.calls = []

    def uploads(self):
        return [{"id": "v1", "snippet": {"title": "The Dark History of Vice City Before GTA 6",
                                         "publishedAt": "2026-11-30T00:00:00Z", "channelId": "me"},
                 "contentDetails": {"duration": "PT9M32S"}, "statistics": {"viewCount": "1200"},
                 "status": {"privacyStatus": "public"}}]

    def report(self, start, end, metrics, dimensions=None, filters=None, **_):
        self.calls.append(metrics)
        if dimensions == "elapsedVideoTimeRatio":
            return [{"elapsedVideoTimeRatio": i / 100, "audienceWatchRatio": 1.0 - i / 100 * 0.6 - (0.2 if i > 40 else 0)}
                    for i in range(1, 101)]
        if dimensions == "insightTrafficSourceType":
            return [{"insightTrafficSourceType": "YT_SEARCH", "views": 700},
                    {"insightTrafficSourceType": "SUBSCRIBER", "views": 100}]
        if "Thumbnail" in metrics:
            raise RuntimeError("not available")
        return [{"views": 1150, "averageViewDuration": 200, "averageViewPercentage": 35.0, "likes": 40,
                 "subscribersGained": 12}]

    def search(self, q, after, **_):
        return [{"id": {"videoId": "x1"}}, {"id": {"videoId": "x2"}}, {"id": {"videoId": "x3"}}]

    def videos(self, ids):
        return [{"id": "x1", "snippet": {"title": "What happened to Tommy Vercetti", "channelId": "c1",
                                         "channelTitle": "Small", "publishedAt": "2026-11-20T00:00:00Z"},
                 "statistics": {"viewCount": "90000"}, "contentDetails": {"duration": "PT14M2S"}},
                {"id": "x2", "snippet": {"title": "Tommy Vercetti ending explained", "channelId": "c2",
                                         "channelTitle": "Big", "publishedAt": "2026-11-25T00:00:00Z"},
                 "statistics": {"viewCount": "50000"}, "contentDetails": {"duration": "PT11M"}},
                {"id": "x3", "snippet": {"title": "Tommy in 30 seconds #shorts", "channelId": "c1",
                                         "channelTitle": "Small", "publishedAt": "2026-11-25T00:00:00Z"},
                 "statistics": {"viewCount": "500000"}, "contentDetails": {"duration": "PT30S"}}]

    def channels(self, ids):
        return [{"id": "c1", "statistics": {"viewCount": "100000", "videoCount": "50", "subscriberCount": "3000"}},
                {"id": "c2", "statistics": {"viewCount": "90000000", "videoCount": "300", "subscriberCount": "900000"}}]


def test_not_connected_without_secrets(monkeypatch):
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(NotConnected):
        YouTube()


def test_collect_learn_and_playbook_find_the_drop_off():
    data = insights.collect(FakeYT(), today=date(2026, 12, 5))
    v = data["videos"][0]
    assert v["averageViewPercentage"] == 35.0 and v["ctr_note"] and len(v["retention"]) == 100
    prods = insights.productions()
    res = insights.learn(data, prods)
    row = res["videos"][0]
    assert row["production"] == "vice-city-dark-history"            # matched by title
    assert row["drop_offs"] and row["drop_offs"][0]["at"].startswith("3:")   # the cliff at ~41% of 9.5 min
    assert row["top_traffic"] == "YT_SEARCH"
    assert not res["enough_data"] and res["next_experiment"]
    md = insights.playbook_md(res, "scout")
    assert "Where viewers leave" in md and "Fewer than 5 videos" in md


def test_scout_ranks_outliers_by_channel_average():
    rows = scout.outliers(FakeYT(), now=datetime(2026, 12, 5, tzinfo=timezone.utc))
    assert rows[0]["channel"] == "Small" and rows[0]["outlier"] == 45.0      # 90k on a 2k-average channel
    assert rows[1]["outlier"] < 1 and len(rows) == 2          # the Short is left out
    assert "tommy" in scout.themes(rows) and "Small" in scout.scout_md(rows)
