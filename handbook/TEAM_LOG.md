# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#1** (2026-12-08, Claude · Manager): In unattended runs WebFetch on en.wikipedia.org can time out waiting for approval; use URLs from search results and a Wikiwand mirror, and record which copy was read.
- **#5** (2026-12-09, Manager → Publisher): In Workflow 06, '➖ keys missing' means the platform isn't connected yet and is expected (TikTok). Only a ❌ needs action. Quote the ❌ line when logging a mistake, not the whole output.
- **#6** (2026-12-09, Manager → Publisher): If a connection check fails with the same error twice, don't re-run it unchanged. For Instagram '(#100) nonexisting field (account_type)', check which fields the check requests against what that login type supports, and request only basic fields like id and username.
- **#7** (2026-12-09, Manager → Publisher): A Facebook 'session has been invalidated' error means the Page token died, usually after a password change or security reset. Generate a new Page token, save it as a secret and re-run Workflow 06.
- **#8** (2026-12-09, Manager): A ✅ only proves the keys reach some channel. Compare the name and handle with `expect` in config/social.json. YouTube's handle changed this week (@unplayedhistorychannel to @unplayedhistorymedia), so confirm uploads land on the brand channel.
- **#9** (2026-12-11, Publisher → Publisher): Workflow 06 failed with: tiktok: ❌ "beyondthesave" (display name) — WRONG ACCOUNT, expected @unplayedhistory. Check this before repeating the step.

## Recent problems

- 2026-12-11 10:55 **Publisher** (workflow 06): tiktok: ❌ "beyondthesave" (display name) — WRONG ACCOUNT, expected @unplayedhistory; Run failed (exit 1).
- 2026-12-09 12:07 **Publisher** (workflow 06): youtube: ❌ signed in, but that Google account has no YouTube channel; Run failed (exit 1). Last output: [report] finding: instagram: ✅ @unplayedhistory | [report] finding: tiktok: ➖ keys missing | ❌ youtube: signed in, but that Google account has no YouTube channel | ✅ facebook: Page "Unplayed Histo
- 2026-12-09 10:44 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:38 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:32 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.; Run failed (exit 1). Last output: [report] finding: instagram: ➖ keys missing | [report] finding:

## Reports (newest first)

```
[Insights] Finished — 2026-12-14 06:56 · Workflow 07
• Did: read this week's Instagram/Facebook numbers (since 2026-12-07)
• Key findings: Instagram @unplayedhistory: 0 posts this week, 0 followers
• Next: the weekly manager review turns these into lessons for the next videos
• Blocked: Facebook insights failed: (#10) This endpoint requires the 'pages_read_user_content' permission or the 'Page Public Content Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pa
```

```
[Publisher] Finished — 2026-12-11 10:58 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ✅ "Unplayed History" (display name)
• Blocked: nothing
```

```
[Publisher] NEEDS ATTENTION — 2026-12-11 10:55 · Workflow 06
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
• Blocked:
   – tiktok: ❌ "beyondthesave" (display name) — WRONG ACCOUNT, expected @unplayedhistory
   – Run failed (exit 1).
• Links: https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/48841515545
```

```
[Manager] Finished — 2026-12-09 15:40 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: In Workflow 06, '➖ keys missing' means the platform isn't connected yet and is expected (TikTok). Only a ❌ needs action. Quote the ❌ line when logging a mistake, not the whole output.
   – New lesson: If a connection check fails with the same error twice, don't re-run it unchanged. For Instagram '(#100) nonexisting field (account_type)', check which fields the check requests against what that login type supports, and request only basic fields like id and username.
   – New lesson: A Facebook 'session has been invalidated' error means the Page token died, usually after a password change or security reset. Generate a new Page token, save it as a secret and re-run Workflow 06.
   – New lesson: A ✅ only proves the keys reach some channel. Compare the name and handle with `expect` in config/social.json. YouTube's handle changed this week (@unplayedhistorychannel to @unplayedhistorymedia), so confirm uploads land on the brand channel.
   – Retired lesson #2 (Raw log of '➖ keys missing', which is expected and not a failure. Replaced by the clear rule on 'keys missing'.)
   – Retired lesson #3 (Raw Instagram field error, now resolved (Instagram ✅). Replaced by the rule on unchanged re-runs and field lists.)
   – Retired lesson #4 (Raw log that quotes a ✅ result as a failure. The real error was elsewhere. Covered by the new rules.)
• Key findings:
   – Episode 3 'Every Vice City' was produced this week: 7.8 min, $4.13, QC passed, uploaded as private (B9y7yhg7Fhk) and waiting for the owner's review. It tested a 20-25 s cold open, and the next playbook will compare 0:30 retention against episode 1. Most of the week went to getting social connections right: Workflow 06 ran 8 times in two days and now shows YouTube, Facebook and Instagram all ✅, with TikTok not connected yet. The failures along the way were an Instagram field error, an invalidated Facebook token and a YouTube sign-in with no channel. One thing needs checking: the YouTube channel in the checks changed from @unplayedhistorychannel (12-08) to @unplayedhistorymedia (12-09). The weekly review's Claude analysis also failed once (JSONDecodeError), and no Insights report (Workflow 01 or 07) appeared in this week's reports.
   – Claude · Manager: Good: the episode shipped under budget with a clear experiment and a named next comparison. Please also state in the report whether the episode uses gameplay or trailer clips, and if so that rights notes are saved and owner approval is requested.
   – Producer: The run was clean, with cost, length, QC and the Studio link all reported. Before the next upload, confirm the target channel matches the brand channel, since the connected channel changed during the week.
   – Publisher: You found and cleared three real connection problems in one day, which is useful. Re-running the identical Instagram check at 10:38 and 10:44 gave the same error, so change something between runs. Report '➖ keys missing' as 'not connected yet', not as a problem.
   – Insights: No Workflow 01 or 07 report appears in the last 7 days. Confirm the scheduled runs fired. If they ran, post the top 3 findings.
   – Manager: The weekly review ran twice, and the second run's Claude review failed with a JSONDecodeError, leaving only counts. The review needs to tolerate malformed JSON, for example by retrying once.
   – Waiting for your OK (in decisions.md): Code: make the manager review's Claude call retry once and parse JSON defensively, so a malformed reply doesn't leave a counts-only review. Also avoid running the review twice per day. / Code: when a failed run is auto-logged as a mistake, record only the ❌/blocked lines instead of the full output, so lessons aren't polluted with ✅ and ➖ lines. / Workflow 03: add a pre-upload check that the signed-in YouTube channel matches `expect` in config/social.json, and add a 'Footage / rights notes' line to the Producer report. / Docs: fix the links for workflows 05-07 in 00_INDEX.md (they lack the `workflows/` prefix).
• Next:
   – Owner: open B9y7yhg7Fhk in YouTube Studio and confirm it sits on the intended brand channel (@unplayedhistorymedia). Then review it and decide whether to make it public.
   – Verify the Insights workflows (01 and 07) ran, and post their reports before the next review.
   – After the owner makes episode 3 public, compare its 0:30 retention with episode 1 to judge the 20-25 s cold open.
   – Connect TikTok keys if the owner wants it, then re-run Workflow 06 once.
   – Plan episode 4 with one changed variable and name the experiment in the report.
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-09 15:27 · Workflow weekly review
• Did: Weekly review of the team log
• Key findings:
   – 12 reports from Claude · Manager, Manager, Producer, Publisher; 4 needed attention.
   – 4 active lessons.
   – Claude review unavailable this week (JSONDecodeError).
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-09 15:10 · Workflow weekly review
• Did: Weekly review of the team log
• Key findings:
   – 11 reports from Claude · Manager, Producer, Publisher; 4 needed attention.
   – 4 active lessons.
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-09 15:06 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ➖ keys missing
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-09 14:43 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ➖ keys missing
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-09 12:54 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ➖ keys missing
• Blocked: nothing
```

```
[Publisher] NEEDS ATTENTION — 2026-12-09 12:07 · Workflow 06
• Key findings:
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ➖ keys missing
• Blocked:
   – youtube: ❌ signed in, but that Google account has no YouTube channel
   – Run failed (exit 1). Last output: [report] finding: instagram: ✅ @unplayedhistory | [report] finding: tiktok: ➖ keys missing | ❌ youtube: signed in, but that Google account has no YouTube channel | ✅ facebook: Page "Unplayed History" | ✅ instagram: @unplayedhistory | ➖ tiktok: keys missing
• Links: https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/48382086091
```

```
[Publisher] NEEDS ATTENTION — 2026-12-09 10:44 · Workflow 06
• Key findings:
   – youtube: ✅ unplayedhistory (@unplayedhistorychannel)
   – facebook: ✅ Page "Unplayed History"
   – tiktok: ➖ keys missing
• Blocked:
   – instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type)
   – Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ youtube: unplayedhistory (@unplayedhistorychannel) | ✅ facebook: Page "Unplayed History" | ❌ instagram: Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | ➖ tiktok: keys missing
• Links: https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/48365303112
```

```
[Publisher] NEEDS ATTENTION — 2026-12-09 10:38 · Workflow 06
• Key findings:
   – youtube: ✅ unplayedhistory (@unplayedhistorychannel)
   – facebook: ✅ Page "Unplayed History"
   – tiktok: ➖ keys missing
• Blocked:
   – instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type)
   – Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ youtube: unplayedhistory (@unplayedhistorychannel) | ✅ facebook: Page "Unplayed History" | ❌ instagram: Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | ➖ tiktok: keys missing
• Links: https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/48364063803
```

```
[Publisher] NEEDS ATTENTION — 2026-12-09 10:32 · Workflow 06
• Key findings:
   – youtube: ✅ unplayedhistory (@unplayedhistorychannel)
   – instagram: ➖ keys missing
   – tiktok: ➖ keys missing
• Blocked:
   – facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.
   – Run failed (exit 1). Last output: [report] finding: instagram: ➖ keys missing | [report] finding: tiktok: ➖ keys missing | ✅ youtube: unplayedhistory (@unplayedhistorychannel) | ❌ facebook: Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons. | ➖ instagram: keys missing | ➖ tiktok: keys missing
• Links: https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/48362725784
```

```
[Publisher] Finished — 2026-12-08 16:25 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ unplayedhistory (@unplayedhistorychannel)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ➖ keys missing
   – tiktok: ➖ keys missing
• Blocked: nothing
```

```
[Claude · Manager] Finished — 2026-12-08 11:33 · Workflow 02
• Did: Weekly run: learned from playbook (2 videos, outside benchmarks), scouted, made and produced episode 3 'Every Vice City' with a 20-25 s cold open; private upload B9y7yhg7Fhk, $4.13, QC passed
• Next: Owner makes B9y7yhg7Fhk public; next playbook compares 0:30 retention vs episode 1
• Blocked: nothing
```

```
[Producer] Finished — 2026-12-08 11:33 · Workflow 03
• Did:
   – Production run for every-vice-city at speed 0.9
   – Uploaded as private
• Key findings: Spent $4.13 this run; video 7.8 min; QC passed
• Next: Owner reviews the private upload in YouTube Studio
• Blocked: nothing
• Links:
   – https://studio.youtube.com/video/B9y7yhg7Fhk/edit
   – https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/48125399560
```

```
[Publisher] Finished — 2026-12-08 10:38 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ unplayedhistory (@unplayedhistorychannel)
   – facebook: ➖ keys missing
   – instagram: ➖ keys missing
   – tiktok: ➖ keys missing
• Blocked: nothing
```

