# Workflow 05: Post a clip to socials

**Goal:** Short vertical clips from each episode on Instagram, Facebook and TikTok (and optionally YouTube Shorts), to bring viewers to the full episode.

**Who:** Publisher (`post-clip.yml`, code in `social/`). The owner approves every post by running it with `action = post`. Claude · Manager can suggest clip start times.

**Schedule:** By hand (Actions → "Post a clip to socials" → Run workflow), within 30 days of producing the episode.

## Steps
1. Run with `action = preview`, the episode folder, a start time and length (≤ 90 s).
2. Watch the clip in the run's attachments (also `chapters.txt` to pick other moments).
3. Happy? Run again with the same settings and `action = post`.
4. Links are saved in `<episode>/publish/social.json`; the run writes an I'm finished report.

## Inputs and outputs
In: the episode's produced files (kept 30 days by the produce run). Out: clip.mp4, posts, social.json, report.

## How we know it worked
Every chosen platform reports a link (or "not connected yet"); views on clips send people to the full episode.

## Improvement notes
- 2026-12-07: Created. Reuses the reels agent's uploaders. TikTok posts land in drafts (inbox mode) until TikTok approves the app.
