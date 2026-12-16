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

## Second-pass image search

Use Python 3.11+ with Pillow (tested with 13.0.0). Install Pillow in your chosen environment with `python3 -m pip install Pillow`. The tests for this pass skip when Pillow is unavailable. Run from the repository root. Use only trusted ZIPs and a new, private output directory for every run.

```sh
python3 scripts/second_pass.py ../latest.zip --previous ../earlier.zip --review --out ../second-review
```

The earlier snapshot is optional. Both archives are checked for duplicate paths, CRC errors and manifest member sizes when a manifest exists. Supply previously recorded hashes via `--sha256` and `--previous-sha256` to check identity too. Without those flags, hashes are recorded but no comparison is claimed.

The command rebuilds the latest linked image set using user pointers without looking for words in messages. It follows the [second-pass procedure](methodology.md#second-pass-procedure). Add `--vision` on macOS to score each distinct readable image. Without this flag, images are unscored. Pillow inspects the first frame. A file Pillow cannot decode is included in the combined unreadable or non-image count.

Keep `second-pass.json` private. It includes checks, counts, per-image hashes, detection results, repeat flags and library upload months. Unknown dates remain unknown. Missing count keys represent zero. Link hints count unresolved submissions with at least one matching readable path by stem, filename, size and dimensions, or library upload time in the same thread. Signals can overlap. They never establish a link. The report excludes raw conversation text.

With `--review`, open the new private.html and save votes before closing. Keep first and second vote files separate. To reconcile, rerun with the same archives and detector settings, adding the saved votes and using a new output path.

```sh
python3 scripts/second_pass.py ../latest.zip --previous ../earlier.zip --first-votes ../first.json --second-votes ../second.json --out ../reconciled
```

Each optional votes file maps SHA-256 hashes to Target, Other or Unsure. Unknown keys and incompatible cross-pass ratings stop the run. Shared labels count once in the combined totals. The target detection breakdown covers only the second review. Historical private votes and galleries are excluded.

### Synthetic check

After running the README example, make a separate copy with one unlinked duplicate and one new image. The earlier files stay unchanged.

```sh
python3 - <<'PY'
from io import BytesIO
from shutil import copyfile
from zipfile import ZipFile
from PIL import Image

copyfile("../maltese-demo/after.zip", "../maltese-demo/extra.zip")
with ZipFile("../maltese-demo/extra.zip", "a") as z:
    z.writestr("copy.png", z.read("file_a.dat"))
    image = BytesIO()
    Image.new("RGB", (64, 64), "blue").save(image, "PNG")
    z.writestr("unlinked.blue.png", image.getvalue())
PY
python3 scripts/second_pass.py ../maltese-demo/extra.zip --previous ../maltese-demo/before.zip --review --out ../maltese-demo/second
```

Expect two distinct second-pass images, one repeat and one additional file. The missing pointer stays unresolved.
