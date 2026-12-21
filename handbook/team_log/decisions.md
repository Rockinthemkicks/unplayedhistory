# Decisions and changes

The owner decides. Claude records approved changes here (newest at the bottom) and the Manager adds
proposals marked PROPOSED. To approve one, tell Claude (or edit it to APPROVED / REJECTED).

### 2026-12-07 — approved by the owner
- APPROVED: Set up the Agent Handbook, workflow docs, team log and I'm finished reports for this project.
- APPROVED: Footage rule changed: licensed or fair-use gameplay/trailer clips are allowed with a rights note per clip, and the owner approves each episode that uses them. Reason: the owner wants to rely less on AI images. Affects: Unplayed History only (Beyond the Lamppost keeps its no-footage rule).
- APPROVED: One AI-agnostic knowledge base: each repo's `handbook/` for the project, the private `agent-hq` repo for portfolio-wide rules, goals and the approval queue.
- APPROVED (2026-12-07): Build Instagram/Facebook/TikTok posting by reusing the reels agent's publisher. Every public post needs the owner (she runs it with action = post).
- APPROVED (2026-12-08): Instagram/Facebook stats are read weekly by the agent with the brand Page's own keys; Muse is not connected to the owner's personal Meta account.

### 2026-12-09 15:40 — proposed by the Manager (waiting for the owner)
- APPROVED (2026-12-09, owner): Code: make the manager review's Claude call retry once and parse JSON defensively, so a malformed reply doesn't leave a counts-only review. Also avoid running the review twice per day.
- APPROVED (2026-12-09, owner): Code: when a failed run is auto-logged as a mistake, record only the ❌/blocked lines instead of the full output, so lessons aren't polluted with ✅ and ➖ lines.
- APPROVED (2026-12-09, owner): Workflow 03: add a pre-upload check that the signed-in YouTube channel matches `expect` in config/social.json, and add a 'Footage / rights notes' line to the Producer report.
- APPROVED (2026-12-09, owner): Docs: fix the links for workflows 05-07 in 00_INDEX.md (they lack the `workflows/` prefix).

### 2026-12-09 — owner approved all 4 proposals above; Claude implemented them (see workflow docs' Improvement notes).

### 2026-12-14 10:59 — proposed by the Manager (waiting for the owner)
- PROPOSED: Code: in Insights runs, when any source reports a blocked error, set the report status to NEEDS ATTENTION instead of 'Finished'.
- PROPOSED: Workflow 07 doc: add the Facebook error #10 fix to the improvement notes. The app needs `pages_read_user_content` or the 'Page Public Content Access' feature in addition to the listed permissions.
- PROPOSED: Code: make the TikTok check in Workflow 06 compare the handle (not only the display name) with `expect`, if the TikTok API returns it.
- PROPOSED: Docs: add the two TikTok and Facebook troubleshooting rows to the Workflow 06 and 07 troubleshooting notes.

### 2026-12-21 02:38 — proposed by the Manager (waiting for the owner)
- PROPOSED: Handbook: add Publisher to 'The team' section, with its role (Workflows 05 and 06: connection checks and social posting), since it files reports and runs workflows but isn't listed.
- PROPOSED: Workflow 03 doc and Producer code: add an 'Uploaded to: <channel handle>' line to the Producer report, checked against `expect`.
- PROPOSED: Workflow 02 doc: add 'footage: yes/no, rights notes saved' to the Manager's episode report line so it can be compared with the Producer's rights-notes line.
- PROPOSED: Workflow 01 doc: when there are no public videos, the Insights report must say 'no public videos to analyse' instead of a generic 'nothing new'.
- PROPOSED: Still waiting from last week's review (no change here): NEEDS ATTENTION status on blocked Insights sources, the Facebook #10 note in Workflow 07, the TikTok handle comparison, and the two troubleshooting rows.
