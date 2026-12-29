# Social posting (YouTube Shorts, Facebook, Instagram, TikTok)

Shared with the reels agent (`Rockinthemkicks/reels-agent`): the same uploaders, the same secret names.
Nothing is ever posted without the owner: either she runs the post workflow with `action = post`, or she taps
**Post everywhere** in Telegram. Platforms whose secrets are missing are skipped and reported ("not connected yet").

Settings: `config/social.json` (which platforms are on, hashtags, YouTube privacy, TikTok mode, AI label).

## Connect each platform (once, on a computer, ~20 min each)

Add each value as a repository secret: GitHub → this repo → Settings → Secrets and variables → Actions.

**Facebook + Instagram**: you need the brand's Facebook **Page**, and its Instagram as a **Business/Creator**
account linked to that Page (Instagram app → Settings → Account type; then link it in the Page's settings).
1. developers.facebook.com → Create app (type *Business*) → add *Instagram Graph API* and *Facebook Login*.
   One app can serve all your brands.
2. Graph API Explorer → select the app → permissions `pages_show_list, pages_read_engagement, pages_manage_posts,
   instagram_basic, instagram_content_publish, business_management` → Generate token → exchange it for a
   long-lived token → call `/me/accounts`, copy this brand Page's `access_token` and `id`.
3. Call `/{page-id}?fields=instagram_business_account` to get the Instagram user ID.
4. Secrets: `FB_PAGE_ID`, `FB_PAGE_TOKEN`, `IG_USER_ID`.

**TikTok**: developers.tiktok.com → create an app (or reuse the reels agent's) → *Login Kit* + *Content Posting API*
→ register a redirect URI. On your computer, in this repo: `pip install requests` then
`python -m social.get_tokens tiktok`, and **sign in as this brand's TikTok account**.
Secrets: `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `TIKTOK_REFRESH_TOKEN`.
Default mode `inbox` puts each video in that TikTok account's drafts to finish posting in the app (works without
TikTok's app review). Switch `tiktok_mode` to `direct` after TikTok approves the app.

**YouTube Shorts** (optional): uses the channel's existing `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`
(if this repo doesn't have them: `python -m social.get_tokens youtube`). Add `youtube` to the platforms to use it.
Uploads stay private until the Google project passes YouTube's audit.

Never paste tokens into a chat, an issue or a file.
