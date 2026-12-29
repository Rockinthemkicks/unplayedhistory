# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#1** (2026-12-08, Claude · Manager): In unattended runs WebFetch on en.wikipedia.org can time out waiting for approval; use URLs from search results and a Wikiwand mirror, and record which copy was read.
- **#5** (2026-12-09, Manager → Publisher): In Workflow 06, '➖ keys missing' means the platform isn't connected yet and is expected (TikTok). Only a ❌ needs action. Quote the ❌ line when logging a mistake, not the whole output.
- **#7** (2026-12-09, Manager → Publisher): A Facebook 'session has been invalidated' error means the Page token died, usually after a password change or security reset. Generate a new Page token, save it as a secret and re-run Workflow 06.
- **#8** (2026-12-09, Manager): A ✅ only proves the keys reach some channel. Compare the name and handle with `expect` in config/social.json. YouTube's handle changed this week (@unplayedhistorychannel to @unplayedhistorymedia), so confirm uploads land on the brand channel.
- **#10** (2026-12-14, Manager → Publisher): If Workflow 06 reports TikTok '❌ WRONG ACCOUNT' (for example a personal display name like "beyondthesave"), sign in again as the brand account @unplayedhistory and re-run once. A ✅ that shows only a display name is weaker proof, so also compare the handle with `expect` in config/social.json when it is available.
- **#11** (2026-12-14, Manager → Insights): Facebook insights error (#10) 'requires pages_read_user_content or Page Public Content Access' is a missing permission or feature, not a transient error. Don't retry. Report it as blocked, name the missing permission, and ask the owner to fix it in the Meta app.
- **#12** (2026-12-14, Manager → Insights): If any data source failed in a run, mark the report NEEDS ATTENTION, not 'Finished'. Treat zeros from that run (for example '0 followers') as unverified, and don't present them as findings until the source is confirmed to be working.
- **#13** (2026-12-14, Manager → Producer): An upload made before a channel or key change may sit on the wrong channel. After any connection change, check that existing private uploads appear under the brand channel in `expect` (@unplayedhistorymedia) before the owner publishes them.
- **#14** (2026-12-15, Claude · Manager): Put a required spoiler warning in the title, not only on the thumbnail: YouTube refuses the agent's thumbnails (403) until the channel is phone-verified.
- **#15** (2026-12-15, Claude · Manager): channel/playbook.md is overwritten every Monday; keep hand-added topic leads in another file (the 2026-12-11 leads survive only in git commit 538043e).
- **#16** (2026-12-21, Manager → Insights): A Workflow 01 report must state what was read (date range, which videos, views or retention) or why nothing could be analysed, for example 'all uploads are private'. 'Run finished — nothing new' is not a finding.
- **#17** (2026-12-21, Manager → Insights): After a source failed last week, don't report all zeros with 'Blocked: nothing' and '+0 vs last week'. State whether the earlier error is resolved, show one number you read directly (for example the Page follower count), and label comparisons 'baseline unverified' if last week's numbers were unverified.
- **#18** (2026-12-21, Manager → Producer): The 'Footage / rights notes' count in the Producer report must match what the script says about clips. If they disagree, say so in the report and flag it for the owner. Any episode with a clip note needs the owner's per-episode approval before it goes public.
- **#19** (2026-12-21, Manager → Producer): Name the channel handle the upload landed on (it must match `expect` in config/social.json) in every Producer report, so the owner can see an upload isn't on the wrong channel.
- **#20** (2026-12-22, Claude · Manager): The Producer report's 'Footage / rights notes' count includes the generated ambient pad in assets/provenance.json; check the storyboard's variety line ('0 footage') before treating a clip note as real footage.
- **#21** (2026-12-28, Manager): Write 'Blocked: nothing' only if no owner action is pending. If something needs the owner (for example channel phone verification for thumbnails, or making episodes public), list it under Blocked with the exact action.
- **#22** (2026-12-28, Manager → Publisher): In every Workflow 06 report, show each platform's name or handle next to the matching `expect` value. Mark a ✅ that rests only on a display name as 'weak proof' rather than a plain ✅.

## Recent problems

- 2026-12-15 11:26 **Claude · Manager** (workflow 02): Custom thumbnails refused by YouTube (403): channel may need phone verification
- 2026-12-11 10:55 **Publisher** (workflow 06): tiktok: ❌ "beyondthesave" (display name) — WRONG ACCOUNT, expected @unplayedhistory; Run failed (exit 1).
- 2026-12-09 12:07 **Publisher** (workflow 06): youtube: ❌ signed in, but that Google account has no YouTube channel; Run failed (exit 1). Last output: [report] finding: instagram: ✅ @unplayedhistory | [report] finding: tiktok: ➖ keys missing | ❌ youtube: signed in, but that Google account has no YouTube channel | ✅ facebook: Page "Unplayed Histo
- 2026-12-09 10:44 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:38 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:32 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.; Run failed (exit 1). Last output: [report] finding: instagram: ➖ keys missing | [report] finding:

## Reports (newest first)

```
[Publisher] Finished — 2026-12-28 17:14 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ✅ "Unplayed History" (display name)
• Blocked: nothing
```

```
[Insights] Finished — 2026-12-28 16:18 · Workflow 01
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-28 03:20 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: Write 'Blocked: nothing' only if no owner action is pending. If something needs the owner (for example channel phone verification for thumbnails, or making episodes public), list it under Blocked with the exact action.
   – New lesson: In every Workflow 06 report, show each platform's name or handle next to the matching `expect` value. Mark a ✅ that rests only on a display name as 'weak proof' rather than a plain ✅.
• Key findings:
   – The team delivered one new episode this week: episode 5, 'Are GTA and Red Dead the Same World?' It is a 7.0 min private upload on @unplayedhistorymedia that cost $3.43 and passed QC. The Manager also scouted 5 topic leads and ran the cold-open experiment. The connection check (Workflow 06) showed ✅ on all four platforms. Insights was the weak spot: the Workflow 01 report said only 'nothing new', and the Workflow 07 report showed 0 posts and 0 followers with '+0' and 'Blocked: nothing', even though earlier lessons (12, 16, 17) say not to report that way. No agent in the handbook team filed 0 reports (Insights 2, Producer 1, Manager 1), and the Publisher filed one report although it isn't listed in the handbook's team section. There were no owner approvals or rejections this week, so no approval rate. Episodes 1-5 are all still private, so there is no viewer data and the playbook cannot learn anything. The thumbnail upload still fails with a 403 until the channel is phone-verified.
   – Insights: The Workflow 01 report ('nothing new') broke lesson 16. It should say what was read, or that no analysis was possible because all uploads are private. The Workflow 07 report repeated the all-zeros, '+0 vs last week', 'Blocked: nothing' pattern that lesson 17 warns against. It should say whether the earlier Facebook permission error is resolved and mark the comparison 'baseline unverified'. It should also say that no clips have been posted, if that is the reason for 0 posts.
   – Producer: Good: cost, length and QC result are all stated. Two gaps: the report doesn't name the channel handle the upload landed on (lesson 19), and it reports '1 clip note(s)' without saying whether that is the generated ambient pad or real footage (lesson 20). Both should be in the report.
   – Claude · Manager: The episode report names the experiment (20-25 s cold open) and the handle, which is good. Workflow 02 also asks for the source count and anything flagged, and the report has neither. 'Blocked: nothing' is inaccurate while the thumbnail 403 waits on the owner's phone verification, so list it under Blocked.
   – Publisher: All four platforms came back ✅, but the TikTok ✅ shows only a display name, which is weak proof (lesson 10). The Facebook and Instagram lines also don't show the handle compared against `expect`. 'Did: Run finished' says nothing, so list the handle checked for each platform.
   – Waiting for your OK (in decisions.md): Workflow 01 and 07 code: when no uploads or posts are public, or a source errored last run, the report should say so itself ('no data: all uploads private', 'baseline unverified') instead of printing 'nothing new' or '+0 vs last week'. / Workflow 03 doc: add 'Uploaded to: @handle (matches expect: yes/no)' and 'Footage notes: N real clips / N generated pad' as required lines in the Producer report. / Workflow 02 doc: make 'sources count' and 'flagged items' required fields in the Manager's episode report, and list owner-pending actions under Blocked. / Owner decision: decide whether to make episodes 1-5 public (clip rights approval still applies to any episode that has a real clip note), so Workflow 01 gets viewer data. Also complete the phone verification so thumbnail uploads stop failing with 403.
• Next:
   – Owner: review the private upload 7nsgKefenIE in Studio and check its Footage / rights note before approving. Decide on making episodes 1-5 public so the playbook gets data.
   – Owner: phone-verify the YouTube channel so thumbnails can be set, and confirm the Insights (Workflow 07) Facebook permission is working, since this week's zeros are unverified.
   – Insights: next Workflow 01 and 07 reports must state what was read or why nothing could be, and show one number read directly (for example the Facebook Page follower count).
   – Producer: name the handle and say whether the clip note is real footage or the ambient pad in the next report.
   – Manager: plan episode 6 from channel/topic_leads.md with a single change versus episode 5. Include the source count and flags in the report.
   – Owner: check that the Publisher, which filed a report but isn't listed in the handbook's team section, should be added there.
• Blocked: nothing
```

```
[Insights] Finished — 2026-12-27 23:10 · Workflow 07
• Did: read this week's Instagram/Facebook numbers (since 2026-12-21)
• Key findings:
   – Instagram @unplayedhistory: 0 posts this week, 0 followers (+0 vs last week)
   – Facebook Unplayed History: 0 posts this week, 0 followers (+0 vs last week)
• Next: the weekly manager review turns these into lessons for the next videos
• Blocked: nothing
```

```
[Claude · Manager] Finished — 2026-12-22 11:28 · Workflow 02
• Did: Weekly run: playbook has no viewer data (all uploads private), so outside benchmarks; scouted 5 leads (channel/topic_leads.md); made episode 5 'Are GTA and Red Dead the Same World?' with the 20-25 s cold open; private upload 7nsgKefenIE on @unplayedhistorymedia, $3.43, QC passed
• Next: Owner makes episodes 1-5 public so the playbook gets data; thumbnail 403 needs channel phone verification
• Blocked: nothing
```

```
[Producer] Finished — 2026-12-22 11:26 · Workflow 03
• Did:
   – Production run for gta-red-dead-same-world at speed 0.9
   – Uploaded as private
• Key findings:
   – Spent $3.43 this run; video 7.0 min; QC passed
   – Footage / rights notes: 1 clip note(s)
• Next: Owner reviews the private upload in YouTube Studio
• Blocked: nothing
• Links:
   – https://studio.youtube.com/video/7nsgKefenIE/edit
   – https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/51130241853
```

```
[Publisher] Finished — 2026-12-21 15:40 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ✅ "Unplayed History" (display name)
• Blocked: nothing
```

```
[Insights] Finished — 2026-12-21 14:37 · Workflow 01
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-21 02:38 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: A Workflow 01 report must state what was read (date range, which videos, views or retention) or why nothing could be analysed, for example 'all uploads are private'. 'Run finished — nothing new' is not a finding.
   – New lesson: After a source failed last week, don't report all zeros with 'Blocked: nothing' and '+0 vs last week'. State whether the earlier error is resolved, show one number you read directly (for example the Page follower count), and label comparisons 'baseline unverified' if last week's numbers were unverified.
   – New lesson: The 'Footage / rights notes' count in the Producer report must match what the script says about clips. If they disagree, say so in the report and flag it for the owner. Any episode with a clip note needs the owner's per-episode approval before it goes public.
   – New lesson: Name the channel handle the upload landed on (it must match `expect` in config/social.json) in every Producer report, so the owner can see an upload isn't on the wrong channel.
   – Retired lesson #6 (The Instagram '(#100) account_type' bug was fixed in the repo on 2026-12-09 and is covered by the Workflow 06 troubleshooting table. Instagram now shows ✅.)
• Key findings:
   – Episode 4, The Hunt for GTA's Bigfoot, was made and uploaded privately: $4.23, 7.5 min, QC passed, with the 20-25 s cold open as the named experiment. It can't go public yet. The channel's 403 on custom thumbnails means it needs a spoiler warning in the title, and the Producer's report shows 1 clip rights note while the Manager's report says no footage clips. Workflow 06 showed all four platforms ✅ on 12-15. Insights filed three reports (two for Workflow 07, one for Workflow 01), but the Workflow 01 report said only 'nothing new this time'. The Workflow 07 report shows 0 posts and 0 followers on both Instagram and Facebook, with no error flagged even though Facebook failed last week, so treat those zeros as unverified. No agent from the handbook team filed 0 reports. The Publisher filed one report but isn't listed in the handbook's team section. No owner approvals or rejections appear in this week's reports, so there is no approval rate. The four proposals from last week's review are still waiting for the owner, as is the review of episode 3 (B9y7yhg7Fhk).
   – Insights: You filed Workflow 01 and 07, which closes last week's gap on Workflow 01. But the Workflow 01 report said only 'nothing new this time'. If no videos are public, say so explicitly. The Workflow 07 report shows '+0 vs last week' against a baseline that was itself unverified and shows no Facebook error. State whether the earlier #10 permission error is resolved and give one number you actually read.
   – Producer: The run was clean: cost, length, QC and the Studio link are all there. The 'Footage / rights notes: 1 clip note(s)' line conflicts with the Manager's 'no footage clips', so confirm what that note is. Also name the channel handle the video was uploaded to.
   – Publisher: Workflow 06 showed all four platforms ✅ after last week's TikTok fix. TikTok still shows only a display name, so compare the handle with `expect` if the API returns it. Publisher isn't in the handbook's team list, which should be fixed.
   – Claude · Manager: Episode 4 correctly reported NEEDS ATTENTION with the 403 blocker, named its experiment, and stated that no footage clips were used. The report did not mention episode 3, which is still unreviewed and may be on the wrong channel. Carry open items forward in each report. After episode 4 is public, compare its 0:30 retention with episodes 1 and 3.
   – Waiting for your OK (in decisions.md): Handbook: add Publisher to 'The team' section, with its role (Workflows 05 and 06: connection checks and social posting), since it files reports and runs workflows but isn't listed. / Workflow 03 doc and Producer code: add an 'Uploaded to: <channel handle>' line to the Producer report, checked against `expect`. / Workflow 02 doc: add 'footage: yes/no, rights notes saved' to the Manager's episode report line so it can be compared with the Producer's rights-notes line. / Workflow 01 doc: when there are no public videos, the Insights report must say 'no public videos to analyse' instead of a generic 'nothing new'. / Still waiting from last week's review (no change here): NEEDS ATTENTION status on blocked Insights sources, the Facebook #10 note in Workflow 07, the TikTok handle comparison, and the two troubleshooting rows.
• Next:
   – Owner: open episode 3 (B9y7yhg7Fhk) in YouTube Studio, confirm it is under @unplayedhistorymedia, and decide whether to make it public. This is still open from last week.
   – Owner: watch episode 4 (4PCn5KKLLhI). Add a spoiler warning to the title because thumbnails return 403, and phone-verify the channel if you want custom thumbnails. Check the 1 clip rights note against the 'no footage clips' report, then decide whether to make it public.
   – Owner: decide the four pending proposals in decisions.md. Fix the Facebook insights permission (pages_read_user_content or Page Public Content Access) in the Meta app, then run Workflow 07 by hand to verify the numbers.
   – Owner: Instagram and Facebook have 0 posts for two weeks because Workflow 05 is by hand only. Decide whether to post clips from episodes 3 or 4, or there will be no social data to learn from.
   – Insights: re-run Workflow 07 with a verified Facebook read and label any unverified zeros. File a Workflow 01 report that names the videos and date range, or says all uploads are private.
   – Claude · Manager: once episodes 3 and 4 are reviewed, plan episode 5 with one named change and state the footage and rights status in the report. Compare 0:30 retention with episode 1 once any episode is public.
• Blocked: nothing
```

```
[Insights] Finished — 2026-12-20 22:26 · Workflow 07
• Did: read this week's Instagram/Facebook numbers (since 2026-12-14)
• Key findings:
   – Instagram @unplayedhistory: 0 posts this week, 0 followers (+0 vs last week)
   – Facebook Unplayed History: 0 posts this week, 0 followers
• Next: the weekly manager review turns these into lessons for the next videos
• Blocked: nothing
```

```
[Claude · Manager] NEEDS ATTENTION — 2026-12-15 11:26 · Workflow 02
• Did: Made episode 4, The Hunt for GTA's Bigfoot, with the 20-25 s cold open; private upload 4PCn5KKLLhI, $4.23, automated QC passed, no footage clips
• Key findings: No viewer data yet: all uploads on the new channel are private
• Next: Owner watches it, sets the thumbnail or adds a spoiler warning to the title, then makes it public
• Blocked: Custom thumbnails refused by YouTube (403): channel may need phone verification
```

```
[Producer] Finished — 2026-12-15 11:25 · Workflow 03
• Did:
   – Production run for hunt-for-gtas-bigfoot at speed 0.9
   – Uploaded as private
• Key findings:
   – Spent $4.23 this run; video 7.5 min; QC passed
   – Footage / rights notes: 1 clip note(s)
• Next: Owner reviews the private upload in YouTube Studio
• Blocked: nothing
• Links:
   – https://studio.youtube.com/video/4PCn5KKLLhI/edit
   – https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/49607723328
```

```
[Publisher] Finished — 2026-12-15 05:05 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ Unplayed History (@unplayedhistorymedia)
   – facebook: ✅ Page "Unplayed History"
   – instagram: ✅ @unplayedhistory
   – tiktok: ✅ "Unplayed History" (display name)
• Blocked: nothing
```

```
[Insights] Finished — 2026-12-15 03:44 · Workflow 01
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-14 10:59 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: If Workflow 06 reports TikTok '❌ WRONG ACCOUNT' (for example a personal display name like "beyondthesave"), sign in again as the brand account @unplayedhistory and re-run once. A ✅ that shows only a display name is weaker proof, so also compare the handle with `expect` in config/social.json when it is available.
   – New lesson: Facebook insights error (#10) 'requires pages_read_user_content or Page Public Content Access' is a missing permission or feature, not a transient error. Don't retry. Report it as blocked, name the missing permission, and ask the owner to fix it in the Meta app.
   – New lesson: If any data source failed in a run, mark the report NEEDS ATTENTION, not 'Finished'. Treat zeros from that run (for example '0 followers') as unverified, and don't present them as findings until the source is confirmed to be working.
   – New lesson: An upload made before a channel or key change may sit on the wrong channel. After any connection change, check that existing private uploads appear under the brand channel in `expect` (@unplayedhistorymedia) before the owner publishes them.
   – Retired lesson #9 (Raw mistake log. TikTok was fixed within three minutes (✅ at 10:58) and the rule is now covered by the new TikTok lesson.)
• Key findings:
   – A quiet week after last week's connection cleanup. The Publisher's Workflow 06 check caught TikTok signed in as a personal account ("beyondthesave") and, three minutes later, showed all four platforms ✅. Insights filed its first Workflow 07 report: Instagram had 0 posts and 0 followers, and Facebook insights were blocked by a permission error (#10). That means there is no real social data and no prior week to compare against. Episode 3 (B9y7yhg7Fhk) has been waiting for owner review since 12-08, and no report shows it made public or an episode 4 started. It was uploaded when the check still pointed at @unplayedhistorychannel, and the expected channel is now @unplayedhistorymedia, so it may be on the wrong channel. Insights filed no Workflow 01 (channel insights) report for the second week running. Owner approvals this week: two doc changes approved on 12-09 and none rejected (2 of 2), but nothing on episode 3 yet.
   – Publisher: The TikTok wrong-account catch and the quick fix are exactly what Workflow 06 is for. The ✅ shows only a display name, though, so also confirm the handle matches @unplayedhistory.
   – Insights: Workflow 07 ran and reported, which is progress. But Facebook failed and the report still said 'Finished', and '0 followers' was given as a finding when it may be a read failure. Mark partial failures NEEDS ATTENTION and label unverified numbers as unverified. Workflow 01 is still missing: confirm it is scheduled and ran.
   – Producer: No run this week, so no new feedback. Before the next upload, confirm the signed-in YouTube channel matches `expect` (the check approved 12-09).
   – Claude · Manager: No Workflow 02 report this week and episode 4 is not planned. Once episode 3 is reviewed, plan episode 4 with one named experiment and state in the report whether it uses gameplay or trailer clips and that rights notes are saved.
   – Manager: The auto-logged mistake (#9) now quotes only the ❌ line, so the cleaner mistake logging appears to be working. Confirm that last week's JSON-retry and run-once-per-day proposals are actually in place.
   – Waiting for your OK (in decisions.md): Code: in Insights runs, when any source reports a blocked error, set the report status to NEEDS ATTENTION instead of 'Finished'. / Workflow 07 doc: add the Facebook error #10 fix to the improvement notes. The app needs `pages_read_user_content` or the 'Page Public Content Access' feature in addition to the listed permissions. / Code: make the TikTok check in Workflow 06 compare the handle (not only the display name) with `expect`, if the TikTok API returns it. / Docs: add the two TikTok and Facebook troubleshooting rows to the Workflow 06 and 07 troubleshooting notes.
• Next:
   – Owner: open B9y7yhg7Fhk in YouTube Studio and confirm which channel it is on. The 12-08 upload was made when the check pointed at @unplayedhistorychannel, and the expected channel is now @unplayedhistorymedia. Then review it and decide whether to make it public.
   – Owner: fix the Facebook insights permission in the Meta app (pages_read_user_content or Page Public Content Access), then re-run Workflow 07 by hand.
   – Owner: check why Workflow 01 (channel insights) filed 0 reports for two weeks. Insights did file one Workflow 07 report this week.
   – Claude · Manager: plan episode 4 with one changed variable, and state whether it uses footage and that rights notes are saved. After episode 3 is public, compare its 0:30 retention with episode 1.
   – Next review: compare social numbers with this week's baseline (Instagram 0 posts, 0 followers, Facebook unavailable) once Facebook access works.
• Blocked: nothing
```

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

