"""The channel agent's learning loop and scout, offline (a fake YouTube; no network, no keys)."""
from datetime import date, datetime, timezone

import pytest

import json
from pathlib import Path

from modules.agent import insights, scout

# the pilot's current YouTube ID (it changed when the episode was re-uploaded to @unplayedhistorymedia)
PILOT_ID = json.loads((Path(__file__).resolve().parents[1] / "episodes/gaming/vice-city-dark-history/production.json")
                      .read_text())["youtube_id"]
from modules.agent.youtube import NotConnected, YouTube


class FakeYT:
    def __init__(self):
        self.calls = []

    def uploads(self):
        return [{"id": PILOT_ID, "snippet": {"title": "The Dark History of Vice City Before GTA 6",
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
    assert row["production"] == "vice-city-dark-history"            # matched by its recorded YouTube ID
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


def test_budget_gate_fails_closed_and_rebuilds_episode_ledger(tmp_path, monkeypatch):
    import json
    from modules.agent import budget_gate
    monkeypatch.delenv("HO_ALLOW_EMPTY_LEDGER", raising=False)
    ep = tmp_path / "my-episode"
    ep.mkdir()
    g = tmp_path / "global.jsonl"
    ok, msg = budget_gate.check(str(ep), str(g))
    assert not ok and "Nothing was spent" in msg                      # no ledger: refuse
    now = datetime.now(timezone.utc).isoformat()
    g.write_text("\n".join(json.dumps(e) for e in [
        {"call_id": "a", "status": "pending", "time": now, "project": "my-episode", "estimate_usd": 4.0},
        {"call_id": "a", "status": "done", "time": now, "actual_usd": 4.0},
        {"call_id": "b", "status": "pending", "time": now, "project": "other", "estimate_usd": 1.0}]) + "\n")
    ok, msg = budget_gate.check(str(ep), str(g))
    assert ok and "This episode: $4.00" in msg and "This month: $5.00" in msg
    assert (ep / "costs.jsonl").exists()                              # rebuilt from the overall ledger
    monkeypatch.setattr(budget_gate, "limits", lambda: {"month": 5.0, "episode": 10.0, "run": 8.0})
    ok, msg = budget_gate.check(str(ep), str(g))
    assert not ok and "monthly limit" in msg


def test_upload_is_private_disclosed_and_never_twice(tmp_path):
    import json
    from modules.agent import upload

    class R:
        def __init__(self, code, js=None, headers=None):
            self.status_code, self._js, self.headers, self.text = code, js or {}, headers or {}, ""

        def json(self):
            return self._js

    class Session:
        def __init__(self):
            self.sent = None

        def post(self, url, params=None, headers=None, data=None, timeout=None):
            if "thumbnails" in url:
                return R(403)
            self.sent = json.loads(data)
            return R(200, headers={"Location": "https://upload/session"})

        def put(self, url, headers=None, data=None, timeout=None):
            return R(200, {"id": "VID123"})

        channel = {"title": "Unplayed History", "customUrl": "@unplayedhistorymedia"}

        def get(self, url, params=None, headers=None, timeout=None):
            return R(200, {"items": [{"snippet": self.channel}]})

    class FakeYT:
        http = Session()

        def _auth(self):
            return {"Authorization": "Bearer x"}

    ep = tmp_path / "ep"
    (ep / "publish").mkdir(parents=True)
    (ep / "publish" / "description.txt").write_text("About this video ...")
    (ep / "production.json").write_text(json.dumps({"title": "A title"}))
    video = tmp_path / "v.mp4"
    video.write_bytes(b"0" * 10)
    thumb = tmp_path / "t.png"
    thumb.write_bytes(b"png")
    yt = FakeYT()
    res = upload.upload(yt, str(ep), str(video), str(thumb))
    assert res["youtube_id"] == "VID123" and res["privacy"] == "private" and res["thumbnail"].startswith("not set")
    st = yt.http.sent["status"]
    assert st["privacyStatus"] == "private" and st["containsSyntheticMedia"] is True
    assert json.load(open(ep / "production.json"))["youtube_id"] == "VID123"
    with pytest.raises(SystemExit):
        upload.upload(yt, str(ep), str(video))
    (ep / "production.json").write_text(json.dumps({"title": "A Title"}))
    yt.uploads = lambda: [{"id": "OLD", "snippet": {"title": "A title"}}]   # uploaded by hand earlier
    with pytest.raises(SystemExit, match="already has"):
        upload.upload(yt, str(ep), str(video))
    yt.uploads = lambda: []
    yt.http.channel = {"title": "The Attention Index", "customUrl": "@theattentionindex"}   # wrong channel
    with pytest.raises(SystemExit, match="Not uploading"):
        upload.upload(yt, str(ep), str(video))
