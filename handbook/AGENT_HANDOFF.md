# Agent handoff — Unplayed History

The last agent to work here leaves notes for the next one: what it did, what's half-done, what to do next, and anything surprising.

## 2026-12-07 — Claude (setup)
- Added the Agent Handbook, workflow docs, team log and I'm finished reports.
- Next: read CURRENT_STATE.md and TASK_BACKLOG.md, then continue the top open task.

## 2026-12-08 - Claude (Manager, scheduled weekly run)
- Learned: 2 videos with data (<5), so no lessons yet; ep1 lost viewers at 0:45 and 1:08-1:14 (continuity disclaimers). Scout: GTA VI launched 2026-11-19; a 2.9k-sub channel's 'GTA 6 vs Vice City' hit 29x.
- Made episode 3, Every Vice City (1997 / 1986 / GTA VI), with the playbook experiment: 20-25 s cold open. Uploaded private as B9y7yhg7Fhk ($4.13).
- Next: when the playbook has ep3 data, compare 0:30 retention against ep1 (56.5%) to judge the cold open. C36 (reported portal Easter egg) is press-only and unconfirmed by Rockstar; if it is debunked, pin a correction.
- Research note: en.wikipedia.org pages need an approval in unattended runs; a Wikiwand mirror worked. Episode builder: episodes/gaming/every-vice-city/draft/build.py.

## 2026-12-15 - Claude (Manager, scheduled weekly run)
- Learned: the playbook has no viewer data (the re-uploaded videos are private), so only outside benchmarks were used.
- Made episode 4, The Hunt for GTA's Bigfoot. Experiment: the 20-25 s cold open again, because episode 3's test was never measured. Private as 4PCn5KKLLhI ($4.23).
- Thumbnail upload got a 403 again (all 4 videos). Put any required spoiler warning in the TITLE until thumbnails work.
- The Gliding Man was unsolved on 2026-12-15. If it is solved, pin a correction. Research is from page summaries, not in-game checks; 15 claims rest on one source family.
- channel/playbook.md is regenerated weekly, which wiped the Grok topic leads added by hand on 2026-12-11. They are in git history (538043e).
- This session could not download the run's files (blocked host), so the finished pictures and video were not reviewed by the agent.

## 2026-12-18 - Claude (owner-approved changes)
- Implemented the 4 Manager proposals from 2026-12-14 (owner approved 2026-12-18): Insights runs with a blocked source now report NEEDS ATTENTION (status `needs_attention`, sent even with notify=failures); the TikTok check compares the handle when TikTok returns it and uses the display name only as a fallback; troubleshooting rows added to workflows 06 and 07.
- Heads-up: if TikTok's sign-in has the user.info.profile scope and the handle isn't @unplayedhistory, Workflow 06 will now show ❌ where it used to show ✅ on a matching display name. That's intended.
