"""Episode 2 spending check: fails closed (exit 1, nothing spent) if the overall ledger wasn't restored or this
episode's own ledger is missing spending the overall ledger records. Uses the pipeline's default $10 episode cap;
no budget is raised. Usage: python3 episodes/gaming/every-3d-protagonist/budget_check.py"""
import os, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "episodes", "gaming", "vice-city-dark-history"))
from pilot_budget import project_totals          # same counting rules as the pilot
from modules.costs import GLOBAL_LEDGER_PATH, ledger_total

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = os.path.basename(HERE)


def main():
    g = os.environ.get("HO_SPEND_LEDGER") or GLOBAL_LEDGER_PATH
    if not os.path.exists(g):
        print(f"::error::The overall spend ledger ({g}) wasn't restored. Not starting; nothing was spent.")
        return 1
    local = ledger_total(os.path.join(HERE, "costs.jsonl"))
    overall = project_totals(g).get(NAME, 0.0)
    if overall > local + 0.005:
        print(f"::error::Overall ledger shows ${overall:.2f} for this episode but its own ledger shows ${local:.2f}. "
              "Not starting; nothing was spent.")
        return 1
    print(f"Episode spend so far: ${local:.2f} of the $10.00 default episode cap.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
