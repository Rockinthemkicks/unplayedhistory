# Privacy policy: Unplayed History Agent

Last updated: 5 December 2026

The Unplayed History Agent is private automation used only by the owner of the Unplayed History YouTube
channel to run that channel. It isn't offered to anyone else, and nobody else signs in to it.

## What it accesses

With the channel owner's permission (Google OAuth), the agent accesses:

- **YouTube Analytics (read-only):** views, watch time, audience retention, likes, subscribers gained,
  thumbnail impressions and click-through rate, and traffic sources for the channel's own videos.
  Revenue data is never requested.
- **YouTube Data (read-only):** the channel's own video list and public details, and public search results
  used to spot trending topics.
- **YouTube uploads:** to upload the channel's own finished videos.

## How it's used

Only to decide what videos to make next and how to improve them, and to upload the channel's own videos.
The data isn't sold, shared or used for advertising.

## Storage

Access credentials are stored as encrypted GitHub Actions secrets and are never published. Summaries of the
channel's own performance (for example average percentage viewed) are written to `channel/playbook.md` in
this repository.

## Your control

The channel owner can revoke access at any time at https://myaccount.google.com/permissions.

## Contact

Open an issue at https://github.com/Rockinthemkicks/unplayedhistory/issues.
