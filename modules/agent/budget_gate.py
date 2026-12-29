"""
Pre-flight spending check for a paid production run (fails closed). Run before any paid step:

  python3 -m modules.agent.budget_gate episodes/gaming/<slug>

- The overall spend ledger must have been restored (an empty or missing ledger would make every
  limit look unspent), unless the owner deliberately starts fresh with HO_ALLOW_EMPTY_LEDGER=1.
- The episode's own ledger is rebuilt from the overall ledger if its cache is missing (every paid
  call is written to both, tagged with the episode), so a lost cache can't reset an episode's spend.
- This month's spending, this episode's spending and the limits are printed; it stops if the month or
  the episode has no room left. The limits come from config/agent.json and are never raised here.
"""
import json
import os
import sys

from ..costs import GLOBAL_LEDGER_PATH, _read, ledger_month_total, ledger_total

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def limits():
    cfg = json.load(open(os.path.join(ROOT, "config", "agent.json")))
    return {"month": float(cfg["monthly_cap_usd"]), "episode": float(cfg["episode_cap_usd"]),
            "run": float(cfg["run_cap_usd"])}


def rebuild_episode_ledger(ep_dir, global_path):
    path = os.path.join(ep_dir, "costs.jsonl")
    name = os.path.basename(os.path.abspath(ep_dir))
    entries = _read(global_path)
    mine = {e["call_id"] for e in entries if e.get("project") == name}
    if not mine:
        return path, 0
    have = {e["call_id"] for e in _read(path)} if os.path.exists(path) else set()
    missing = [e for e in entries if e["call_id"] in mine and e["call_id"] not in have]
    if missing:
        with open(path, "a") as f:
            for e in missing:
                f.write(json.dumps(e) + "\n")
    return path, len(missing)


def check(ep_dir, global_path=None):
    global_path = global_path or GLOBAL_LEDGER_PATH
    lim = limits()
    if not (os.path.exists(global_path) and os.path.getsize(global_path) > 0) \
            and os.environ.get("HO_ALLOW_EMPTY_LEDGER") != "1":
        return False, "The overall spend ledger wasn't restored, so spending limits can't be checked. Nothing was spent."
    path, added = rebuild_episode_ledger(ep_dir, global_path)
    month = ledger_month_total(global_path)
    episode = ledger_total(path) if os.path.exists(path) else 0.0
    msg = (f"This month: ${month:.2f} of ${lim['month']:.2f}. This episode: ${episode:.2f} of ${lim['episode']:.2f}. "
           f"Per run: ${lim['run']:.2f}." + (f" (Rebuilt {added} episode ledger entries from the overall ledger.)"
                                             if added else ""))
    if month >= lim["month"]:
        return False, msg + " The monthly limit is used up; production waits for next month."
    if episode >= lim["episode"]:
        return False, msg + " This episode's limit is used up."
    return True, msg


if __name__ == "__main__":
    ok, msg = check(sys.argv[1])
    print(msg)
    sys.exit(0 if ok else 1)
