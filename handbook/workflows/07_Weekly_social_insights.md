# Workflow 07: Weekly social insights

**Goal:** Know what worked on Instagram and Facebook each week, so the next videos are better.

**Who:** Insights (`social-insights.yml`, code `social/insights.py`). Read-only, using the brand Page's own keys; no personal account is ever connected (owner decision 2026-12-08, replaces Muse for social stats).

**Schedule:** Sundays 5:11 PM Mountain, before the weekly manager review.

## Steps
1. Read the week's Instagram and Facebook posts and their reach, views, likes, comments, saves, shares.
2. Find the best and weakest post, follower change, and questions that keep coming up in comments (no commenter names).
3. Write `handbook/SOCIAL_INSIGHTS.md`, add the week to `team_log/social_insights.jsonl`, post an I'm finished report.

## Inputs and outputs
In: FB_PAGE_ID, FB_PAGE_TOKEN, IG_USER_ID. Out: SOCIAL_INSIGHTS.md, history, report.

## How we know it worked
A report every Sunday; the manager review cites it when proposing lessons.

## Improvement notes
- 2026-12-08: Created (owner chose agent-read insights over giving Muse access to her Meta account).
- 2026-12-09: Needs the System User token permissions `read_insights`, `instagram_manage_insights` and `pages_read_engagement`, and IG_USER_ID must belong to the Instagram linked to this Page (else error #10). Runs Sundays 5:11 PM MT; if no report appears, run it by hand from Actions.
