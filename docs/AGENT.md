# The Unplayed History agent

Owner decision (2026-12-05): the agent runs the channel on its own, as long as it keeps learning and
developing. It plans, writes, produces and (once YouTube allows it, see below) publishes, inside hard
limits it can't raise.

## The loop

1. **Learn (weekly, free).** `Channel insights` workflow, Mondays: pulls the channel's analytics
   (read-only), finds the exact lines where viewers leave, compares videos, and writes
   `channel/playbook.md`. Patterns are only called lessons once there are 5+ videos with data; before
   that the playbook leans on outside benchmarks.
2. **Scout (weekly, free).** Niche videos beating their own channel's average views ("outliers"), plus the
   agent's own web research: news, X, TikTok (trends tend to reach YouTube weeks later), Reddit,
   release calendars and anniversaries.
3. **Plan.** Picks the next topic from the scout and the playbook, and changes one thing per video (the
   playbook's "next experiment") so results can be attributed.
4. **Make.** Research with sources, script, fact-check, storyboard, free preview. The agent records the
   research, outline and script approvals itself (standing authorization) only when the checks pass.
5. **Produce and upload.** The `Produce an episode` workflow (episode folder name, speed, `RUN`): budget gate
   (fails closed), paid production within the limits, package, thumbnail, publication rights check, then a
   private upload with the AI disclosure set. It never uploads the same episode twice.
6. **Publish.** See "Publishing" below. Then back to 1.

## Hard limits (config/agent.json; only the owner changes them)

- Spending: $30 per calendar month (`HO_MONTHLY_CAP`, checked before every paid call), $10 per episode,
  $8 per run. Every paid call goes through the spending ledger; limits fail closed.
- Facts: every claim needs a source; unsupported claims are cut or flagged, never filled in. A script
  whose claim check fails isn't produced.
- Rights: no downloaded footage, music or art. Owner-supplied assets only, with rights recorded; the
  storyboard's rights check blocks anything unverified.
- Images never name protected characters, brands or logos. Continuities stay separate.
- Topics: anything the scout and playbook point to, within YouTube's rules (owner decision, 2026-12-05).
  Story content from recent releases (e.g. GTA VI) carries a clear spoiler warning up front. Each new
  subject gets its own config/franchises/<id>.json.
- AI disclosure: uploads set YouTube's altered/synthetic-content flag honestly.
- The owner can stop it at any time: disable the scheduled task or the workflows.

## Publishing

YouTube locks videos uploaded through an API project that hasn't passed YouTube's compliance audit as
private, and that lock can't be appealed. Until the project passes the audit, the agent uploads finished
episodes as **private** and notifies the owner, who makes them public in YouTube Studio (one tap). The
agent can prepare the audit application.

## One-time setup (owner, ~10 minutes, on a computer)

1. Go to https://console.cloud.google.com and create a project named "Unplayed History Agent".
2. APIs & Services → Library: enable **YouTube Data API v3** and **YouTube Analytics API**.
3. OAuth consent screen (Google Auth Platform): type **External**, app name "Unplayed History Agent", your
   email. Under Audience, press **Publish app** so it's "In production". In "Testing", Google expires the
   token after 7 days. The "unverified app" warning you'll see when signing in is expected for your own
   use.
4. Credentials → Create credentials → **OAuth client ID** → type **Web application**. Under Authorized
   redirect URIs add `https://developers.google.com/oauthplayground`. Create, then copy the **Client ID**
   and **Client secret**.
5. Open https://developers.google.com/oauthplayground → gear icon (top right) → tick **Use your own OAuth
   credentials** → paste the Client ID and secret.
6. In "Step 1", type these three scopes into the box (space-separated) and press **Authorize APIs**:
   `https://www.googleapis.com/auth/yt-analytics.readonly https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/youtube.upload`
   Sign in with the account that owns the channel; if asked which channel, pick **Unplayed History**. On
   the warning screen choose Advanced → Go to Unplayed History Agent → Allow.
7. "Step 2" → **Exchange authorization code for tokens** → copy the **Refresh token**.
8. On GitHub: the repo → Settings → Secrets and variables → Actions → **New repository secret**, three
   times: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

Never paste these into a chat, an issue or a file. The workflows read them as secrets.
