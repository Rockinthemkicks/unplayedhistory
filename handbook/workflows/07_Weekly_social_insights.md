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
- 2026-12-18: Facebook error #10 "requires the 'pages_read_user_content' permission or the 'Page Public Content Access' feature" is a missing permission, not a passing error: don't retry. In the Meta app ("Reels Agent"), add `pages_read_user_content` to the System User token (or get the Page Public Content Access feature), re-fetch FB_PAGE_TOKEN, then re-run this workflow by hand. A run with any blocked source now reports NEEDS ATTENTION instead of Finished (approved by the owner).

## Troubleshooting
| Message | What it means | Fix |
|---|---|---|
| Facebook "(#10) This endpoint requires the 'pages_read_user_content' permission or the 'Page Public Content Access' feature" | The token lacks a permission the insights endpoint needs | Add `pages_read_user_content` to the System User token in the Meta app, re-fetch FB_PAGE_TOKEN, re-run by hand |
| Instagram/Facebook "(#10) … pages_read_engagement" | IG_USER_ID belongs to an Instagram not linked to this Page, or the permission is missing | Link the Instagram to the Page and copy its id from `me/accounts`; check the token's permissions |
| Report says NEEDS ATTENTION | At least one source was blocked | Read the Blocked line and fix that platform; the other sources' numbers were still saved |
