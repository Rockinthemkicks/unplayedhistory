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
