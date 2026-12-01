"""After the paid render (free, local): thumbnail options and the draft YouTube package for owner review.
Not the approved publishing package; uploading always needs separate authorization.
Usage: python3 episodes/gaming/every-3d-protagonist/draft/finish.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "episodes", "gaming", "vice-city-dark-history", "draft"))
from make_thumbnail import make
from modules.gaming.config import load_production
from modules.gaming.packaging import build_package, DESCRIPTION_LIMIT
from modules.gaming import provenance
from modules.costs import ledger_actual_total, ledger_total

EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPTIONS = [  # (file, background visual id, lines)
    ("thumb_1_every_protagonist.png", "thumbnail_bg", ("EVERY", "PROTAGONIST")),
    ("thumb_2_six_lives.png", "img_six_chairs", ("SIX LIVES", "ONE WORLD")),
    ("thumb_3_what_happened.png", "img_bridge", ("WHAT", "HAPPENED?")),
]


def main():
    prod = load_production(os.path.join(EP, "production.json"))
    assets = {a["id"]: a for a in provenance.load(EP)["assets"]}
    out = os.path.join(EP, "out")
    os.makedirs(os.path.join(out, "thumbnails"), exist_ok=True)
    for name, vid, lines in OPTIONS:
        if vid in assets:
            print(make(os.path.join(EP, assets[vid]["path"]), os.path.join(out, "thumbnails", name), lines, "left",
                       tag="UNPLAYED HISTORY · GTA 3D ERA 1984-2001"))
    script = json.load(open(os.path.join(EP, "script.json")))
    dossier = json.load(open(os.path.join(EP, "research.json")))
    qc = json.load(open(os.path.join(out, "qc_report.json")))
    desc = build_package(prod, script, dossier, qc["chapters"], provenance.load(EP), os.path.join(out, "publish_draft"))
    cost = {"episode_actual_usd": round(ledger_actual_total(os.path.join(EP, "costs.jsonl")), 4),
            "episode_budget_count_usd": round(ledger_total(os.path.join(EP, "costs.jsonl")), 4),
            "description_chars": len(desc),
            "problems": [] if len(desc) <= DESCRIPTION_LIMIT else [f"description is {len(desc)} characters"]}
    json.dump(cost, open(os.path.join(out, "publish_draft", "cost.json"), "w"), indent=2)
    print(json.dumps(cost, indent=2))
    return 1 if cost["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
