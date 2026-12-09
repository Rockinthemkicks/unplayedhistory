# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#1** (2026-12-08, Claude · Manager): In unattended runs WebFetch on en.wikipedia.org can time out waiting for approval; use URLs from search results and a Wikiwand mirror, and record which copy was read.
- **#2** (2026-12-09, Publisher → Publisher): Workflow 06 failed with: ➖ instagram: keys missing ➖ tiktok: keys missing. Check this before repeating the step.
- **#3** (2026-12-09, Publisher → Publisher): Workflow 06 failed with: ❌ instagram: Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) ➖ tiktok: keys missing. Check this before repeating the step.
- **#4** (2026-12-09, Publisher → Publisher): Workflow 06 failed with: ✅ instagram: @unplayedhistory ➖ tiktok: keys missing. Check this before repeating the step.

## Recent problems

- 2026-12-09 12:07 **Publisher** (workflow 06): youtube: ❌ signed in, but that Google account has no YouTube channel; Run failed (exit 1). Last output: [report] finding: instagram: ✅ @unplayedhistory | [report] finding: tiktok: ➖ keys missing | ❌ youtube: signed in, but that Google account has no YouTube channel | ✅ facebook: Page "Unplayed Histo
- 2026-12-09 10:44 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:38 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:32 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.; Run failed (exit 1). Last output: [report] finding: instagram: ➖ keys missing | [report] finding:

## Reports (newest first)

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

