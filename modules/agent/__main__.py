"""python3 -m modules.agent weekly   — collect analytics, learn, scout, write channel/playbook.md (read-only, free)."""
import sys

from . import insights, scout
from .youtube import NotConnected, YouTube


def weekly():
    try:
        yt = YouTube()
        yt.my_channel()
    except NotConnected as e:
        print(f"[agent] {e}")
        insights.write({"videos": [], "lessons": [], "enough_data": False, "next_experiment": None},
                       f"Not run: {e}")
        return 0
    data = insights.collect(yt)
    result = insights.learn(data, insights.productions())
    try:
        md = scout.scout_md(scout.outliers(yt))
    except RuntimeError as e:
        md = f"The scout couldn't run this week: {str(e)[:200]}"
    insights.write(result, md)
    print(open(insights.os.path.join(insights.CHANNEL_DIR, "playbook.md")).read())
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "weekly"
    sys.exit({"weekly": weekly}[cmd]())
