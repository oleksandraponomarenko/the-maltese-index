# From archive records to a review queue

## Two snapshots

The owner requested the first export on December 4 and received it on December 6, 2026. She downloaded the second on December 16. Their last observed messages were on December 4 and 15 respectively. Delivery dates do not establish the service’s snapshot times.

The original study counted ZIP entries and byte sizes, recorded SHA-256 checksums and streamed two numbered JSON arrays per export. A checksum supports repeat comparisons. It cannot prove an export is complete. This workflow does not test every ZIP member for corruption.

Each conversation has a mapping of nodes. Follow parent links to recover ancestry. Count a nonempty message once by conversation and message ID, falling back to its node key. This includes alternative branches without repeatedly counting their shared ancestors. The first occurrence of a duplicated conversation ID wins. A changed role or content under the same key is counted separately from new records. Cross-chat copies with distinct keys remain distinct.

The text measure uses string parts, text fields in structured parts and a fallback content text field. Words are Unicode word runs with internal apostrophes or hyphens. The rough token estimate divides character count by three, with no tokenizer or language calibration. Dialogue requires a nonblank text or multimodal text record from a user or assistant. The broader record count includes service types.

An exploratory pass on the difference grouped active-branch dialogue into 1,707 blocks around user turns. Lexical rules matched multiple categories in 713 blocks and none in 449. This was a separate exploratory analysis. The public CLI does not reproduce private topic extraction or validate semantic classes.

## Image retrieval

Use only image asset pointers inside user messages. This identifies the submitting role. A user can also submit a screenshot, drawing or previously generated image. Match the pointer’s last component to a unique root file stem. Leave ambiguous or missing files unresolved. Matching by size and dimensions did not recover a reliable additional set.

Group identical bytes by SHA-256. Crops and re-encodings may remain separate. Recompute distinct files within each period in Europe/Kyiv time. A photograph can therefore count in several months. Emily arrived in late February 2026, so March begins the first full observation month.

The local macOS Vision animal request examines the highest ranked label for each observation. A dog score of at least 0.5 qualifies. A processing failure is recorded separately. For each submission, check the caption, up to four parent nodes and up to five unambiguous successor nodes. Stop forward traversal before the next user multimodal message. Only text and multimodal text are used in the forward window. A split ends forward traversal. The original rule includes multilingual spelling variants and breed terms. Broad terms can match unrelated material.

A unique image qualifies when Vision detects a dog and at least one submission within that period has a lexical cue. All submissions of qualifying files within the period contribute to candidate submissions. No face recognition or breed identification is claimed.

## What the detector can establish

The pipeline did not perform optical character recognition (OCR). Context matching reads text fields from the conversation export. It does not transcribe names, signs or captions embedded in image pixels. A screenshot appearing in a review queue is not evidence of a positive dog detection.

The unit of review is an image. The owner marks Emily as present even if a second dog appears. A positive animal detection in that frame cannot tell us which dog triggered the match. An owner-confirmed image of Emily without a dog detection counts as a missed detection. Control images marked Other are not false positives unless the specific rule under evaluation predicted a positive result.

## Validation design

The review question was “Is Emily visible anywhere in this image?” Other Maltese dogs, breed illustrations, grooming posters and reference collections without Emily count as Other. A second dog in the frame does not disqualify Emily. The binary labels cannot distinguish another dog from a toy, artwork or a screenshot. The owner identified one toy horse among the first-pass errors. Other suggested error categories have no separately verified counts.

The first gallery grouped images by visual and contextual signals. The owner rated the first 20 shuffled joint matches. The second gallery included every distinct readable image from the remaining paths, including byte-identical copies of previously indexed files. The owner completed all four groups. The first and second reviews share one identical rating. Neither review was blinded to the grouping.

## Second-pass procedure

1. Check both ZIPs against earlier SHA-256 digests, per-entry CRCs and manifest sizes.
2. Take the union of member paths, excluding paths resolved in the later snapshot. Prefer the later file at a shared path. Exclude JSON, HTML and text files. Try Pillow on the remaining members. For animated files the preview shows a single frame.
3. Deduplicate readable images by SHA-256. Apply the same Vision dog threshold of 0.5 without requiring nearby text. Record repeats against the first index separately. No image in the second review returned a detector failure.
4. Use the library upload month of the first path in sorted order for each hash. Keep these dates separate from message dates. Inspect missing IDs, filenames, file sizes and dimensions, and time proximity in the same conversation. Timing alone cannot authenticate a link.
5. Join votes by file hash, check shared labels for conflicts and count each file once. Keep upload counts, distinct files and manual decisions separate.

The second review used a private case-specific gallery. The public sample reviewer shows all resolved files in first-seen order with predictions hidden. It is a separate interface.

For a formal estimate, define the sampling frame first. Randomly sample each stratum, record sample sizes, keep uncertain labels separate, and weight results by stratum size. Inspect misses as well as hits. Unlinked images remain outside the measured population. No population performance estimate has been made.

The public chart is a fixed aggregate rendering. June and July are suppressed because only four and six submissions resolved respectively. A dash means insufficient coverage. A measured zero in a sufficiently covered month would display as 0.
