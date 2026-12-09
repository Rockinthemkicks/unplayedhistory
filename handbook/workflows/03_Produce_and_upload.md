# Workflow 03: Produce and upload

**Goal:** Turn an approved script into a finished, QC-passed private upload within budget.

**Who:** Producer (`produce-episode*.yml`, `produce-full-episode.yml`).

**Schedule:** Run workflow with the episode folder.

## Steps
1. Budget gate (fails closed).
2. Narration, images, assembly.
3. QC (loudness, pacing, duration).
4. Package + thumbnail, private upload with AI disclosure.
5. Report: cost, length, QC result, Studio link.

## Inputs and outputs
In: production.json. Out: video, QC report, spend ledger, report.

## How we know it worked
QC passed, spend under limits, report has the cost and link. A failure is logged automatically as a mistake.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-09: Before uploading, the uploader checks the YouTube key reaches the channel in config/social.json `expect` and refuses otherwise. The Producer report has a 'Footage / rights notes' line. (Owner-approved.)
