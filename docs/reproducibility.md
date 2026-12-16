# Reproducing the workflow

Use a trusted local export on a computer with Python 3.11+ and the Europe/Kyiv time zone database. Tested on macOS with Python 3.13. The portable counting path uses the standard library. Other operating systems are untested. The detector requires macOS Vision and the Objective-C runtime. It uses CPU inference. No GPU or remote service is required. There is no measured minimum RAM. Allow memory for the largest conversation, a record digest index and any optional gallery. Keep the ZIP and all outputs in a private directory outside the checkout.

## Run

Start with the synthetic commands in the README. For your own data, replace the example paths below. Use a new output directory each time.

```sh
python3 scripts/index.py ../latest.zip --previous ../earlier.zip --out ../private-counts
python3 scripts/index.py ../latest.zip --vision --cue 'Emily|Maltese' --out ../private-dogs
```

Omit --cue for the study’s multilingual pattern. The example above intentionally narrows it. The argument is a case-insensitive Python regular expression. Consider shell history before entering sensitive terms. Without --vision the report omits dog and candidate counts. Comparison uses record keys in both snapshots. It rereads both ZIPs on each run.

For a private review, use a Python environment with Pillow installed and add --review to either run. The gallery embeds thumbnails of all resolved images, including non-candidates. Open private.html locally, choose Target, Other or Unsure, then save votes to a private directory. Unsaved labels disappear on reload. Vote keys are image hashes. No automatic upload, vote import or quality estimate is implemented.

## Files and boundaries

The loader expects conversations.json or numbered conversations-*.json arrays at the ZIP root, mapping nodes, Unix timestamps and root-level file assets. Unsupported or malformed inputs may stop the run. An unreadable thumbnail may stop optional gallery creation. Keep filenames unique. Use only archives you trust.

summary.json holds local checksums, inventory, role, image and monthly counts. Optional previous and delta sections describe comparison. An image that appears twice in two months counts once in each month and once globally. To reproduce the post-arrival figure, filter the events returned by scan to months from 2026-03 through 2026-12 before calling summary. The public dashboard is a case study snapshot. It does not load personal reports.

Never publish exports, private.html, votes, summary files, raw identifiers or logs. The ignore file is a convenience. Inspect staged files manually before sharing.

## Scope of this release

The public CLI reproduces the first-pass inventory and retrieval logic. The [second-pass procedure](methodology.md#second-pass-procedure) documents a separate local investigation. The private galleries, votes, library records and case-specific processing scripts are excluded. Published group totals allow arithmetic checks but do not allow independent re-identification of Emily.
