# Review 10: finished episode ("The Dark History of Vice City Before GTA 6")

**Run:** Actions run [46207455541](https://github.com/Rockinthemkicks/unplayedhistory/actions/runs/46207455541),
2026-11-29, narration speed 0.9.

- Started after the owner confirmed RUN.
- Succeeded in 23 minutes.
- Download: `vice-city-full-episode`, 149 MB, kept until 2026-12-29.

## Results

| | |
|---|---|
| Video | 1920x1080 (16:9), H.264, 9 min 34 s (573.9 s), 11 chapters, 85 scenes, 113 shots |
| Technical QC | **Passed**: codec, pixel format, size, audio, decodes to the end, duration matches the narration (±1 s) |
| Loudness | **-14.3 LUFS**, true peak -1.6 dBTP, LRA 6.3. Target is -14 / -1.5; the limiter fix worked. The test was at -15.7. |
| Pace | 1,472 words; 167 wpm while speaking, 154 wpm overall. Not padded. |
| Images | 32 generated; 7 reused from the test (Corporal reference sheet, five approved illustrations, thumbnail background) |
| Narration | 75 clips generated; 10 reused from the test |
| Description | 4,586 characters, under YouTube's 5,000 limit. No problems flagged. |

## Cost

| | Ledger count | Actual |
|---|---|---|
| Earlier test runs | $1.03 | |
| Speed comparison | $0.22 | |
| This run | $4.05 | $3.99 |
| **Pilot total** | **$5.30** | |
| Pilot ceiling | $15.00 | $9.70 left |

The ledger count is the figure the limit uses: each call counts at the higher of its estimate and its
actual cost.

The spending records and this episode's paid media were saved after the run. A re-render to fix
anything visual costs $0 in paid calls, provided it happens before the saved files expire, about 7 days
after the last run.

## What's in the download

- **Video:** `documentary.mp4`.
- **Captions:** `captions.srt`. Captions are also burned into the video.
- **Thumbnails:** `thumbnails/`
  - `thumb_1_built_on_crime.png` (primary);
  - `thumb_2_built_on_crime_faceoff.png`;
  - `thumb_3_before_tommy.png`;
  - `thumb_4_hidden_empire.png`.
- **Draft publishing package:** `publish_draft/`
  - `description.txt` (with chapter timestamps), `chapters.txt`, `sources.json`;
  - `monetization_checklist.md`, `cost.json`.
- **Reports:** `qc_report.json`, `chapters.json`, `estimate.json`, `ledger_tail.jsonl`.

## Not yet checked (needs eyes on the video)

The download is blocked from Claude's workspace, so nobody has watched it yet. The owner's review
should cover:

1. **The 32 new illustrations:**
   - the Corporal looks consistent across the episode;
   - no image resembles a real game character, logo or brand;
   - nothing graphic.
2. **Chapter 9 boards and the finale:** the evidence boards reveal on cue, and the corrected finale
   order plays as intended.
3. **Captions:** they stay in sync and don't cover anything important.
4. **Thumbnails:** pick one. Built on Crime is the approved primary.

Anything found can be fixed and re-rendered from the saved images and narration at no paid cost.

## Before publishing (separate authorization needed)

- Choose the final title: keep the approved one, or *"The Dark History of the Original Vice City (Before GTA 6)"*.
- Replace the SOURCES.md link in the description with a permanent link.
- YouTube upload settings:
  - "altered or synthetic content": likely not required for stylized art; ticking it is harmless;
  - "made for kids": no;
  - add the chapters from `description.txt`;
  - optionally upload `captions.srt`. It would add a second caption track on top of the burned-in
    one.
- Re-check `monetization_checklist.md` against YouTube's current policies at upload.

Nothing has been published, and nothing has been merged.
