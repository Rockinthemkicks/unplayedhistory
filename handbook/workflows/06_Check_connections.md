# Workflow 06: Check connections

**Goal:** Every saved key reaches the right brand account (never a personal one), and expired keys are caught early.

**Who:** Publisher (`check-connections.yml`, code `social/check.py`). Read-only.

**Schedule:** Mondays, and Run workflow after connecting or re-connecting any platform.

## Steps
1. Sign in to each platform with the repo's saved keys; read the account name only.
2. Compare it with `expect` in `config/social.json`.
3. Report ✅ right account / ❌ wrong account or rejected key / ➖ not connected yet.

## Inputs and outputs
In: repo secrets. Out: run summary + I'm finished report (Telegram if set up).

## How we know it worked
All connected platforms show ✅. A ❌ is fixed the same day: remove the wrong key and sign in again as the brand.

## Improvement notes
- 2026-12-08: Created after the owner asked to double-check each agent's connection to each page.

## Troubleshooting (seen 2026-12-08/09)
| Message | What it means | Fix |
|---|---|---|
| Facebook "Cannot parse access token" | The saved key is garbled (quotes, spaces, cut off) | Re-copy the Page token from Graph API Explorer and paste only the value |
| Facebook "Session has been invalidated" | A password change or reconnect cancelled the old key | Generate a new System User token, re-fetch the Page token, update FB_PAGE_TOKEN |
| Instagram "(#100) account_type" | Bug in this check (fixed 2026-12-09), not your keys | Nothing; update the repo |
| Instagram "(#10) … pages_read_engagement" | IG_USER_ID belongs to an account not linked to this Page | Link the Instagram to the Page, then copy its id from `me/accounts` |
| ❌ WRONG ACCOUNT | The key reaches a different account | Remove it and sign in again as the brand, or fix `expect` in config/social.json if the handle changed |

Only ❌ fails the run. ➖ "keys missing" just means not connected yet.
- 2026-12-09: Troubleshooting table added; failed runs now list only the ❌ lines (approved by the owner).
