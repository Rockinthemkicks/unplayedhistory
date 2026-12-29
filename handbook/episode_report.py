"""I'm finished report for a produce workflow (documentary engine).

    python3 -m handbook.episode_report <episode_dir> <job_status> [workflow_number]

Reads <episode_dir>/out/qc_report.json and <episode_dir>/publish/upload.json when they exist.
"""
import json
import os
import sys
from pathlib import Path

from . import kit


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    ep = Path(argv[0])
    status = argv[1] if len(argv) > 1 else "success"
    wf = argv[2] if len(argv) > 2 else "03"
    did, findings, blocked, links = [], [], [], []
    speed = os.environ.get("SPEED")
    did.append(f"Production run for {ep.name}" + (f" at speed {speed}" if speed else ""))
    qc = ep / "out" / "qc_report.json"
    if qc.exists():
        try:
            r = json.loads(qc.read_text())
            findings.append(f"Spent ${r.get('spent_this_run_usd', 0):.2f} this run; "
                            f"video {r.get('duration_seconds', 0) / 60:.1f} min; "
                            f"QC {'passed' if (r.get('qc') or {}).get('passed') else 'FAILED'}")
        except Exception as e:
            findings.append(f"QC report unreadable ({e.__class__.__name__})")
    # Footage / rights notes line (approved 2026-12-09): licensed or fair-use clips need a note each.
    notes = sorted(list(ep.glob("rights*.json")) + list(ep.glob("assets/provenance.json")))
    count = 0
    for n in notes:
        try:
            data = json.loads(n.read_text())
            count += len(data) if isinstance(data, (list, dict)) else 0
        except Exception:
            pass
    findings.append(f"Footage / rights notes: {count} clip note(s)" if count else
                    "Footage / rights notes: no licensed or fair-use clips used (original visuals only)")
    up = ep / "publish" / "upload.json"
    if up.exists():
        try:
            u = json.loads(up.read_text())
            vid = u.get("youtube_id")
            if vid:
                did.append("Uploaded as private")
                links.append(f"https://studio.youtube.com/video/{vid}/edit")
        except Exception:
            pass
    run = kit._run_url()
    if status != "success":
        blocked.append(f"The run ended with status '{status}'. See the run log for the failing step.")
        kit.learn("Producer", f"Production of {ep.name} ended '{status}'; read the failing step before re-running.",
                  source="automatic, from a failed run", applies_to="Producer", kind="mistake")
    if run:
        links.append(run)
    kit.report("Producer", wf, did=did, findings=findings, blocked=blocked, links=links,
               next=["Owner reviews the private upload in YouTube Studio"] if up.exists() and status == "success" else [],
               status="ok" if status == "success" else "failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
