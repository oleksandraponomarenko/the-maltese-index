# The Maltese Index · aggregate results

Research date December 16, 2026. The two snapshots overlap. Adding their sizes or record counts would double-count much of the archive. GB uses decimal units.

| Measure | December 6 export | December 16 export |
|---|---:|---:|
| ZIP bytes | 1,770,399,552 | 1,839,303,547 |
| Uncompressed bytes | 2,184,135,516 | 2,286,276,669 |
| ZIP entries | 3,281 | 3,524 |
| Conversations | 124 | 134 |
| All message records | 102,171 | 107,839 |
| User records | 31,172 | 32,912 |
| Assistant records including service records | 70,999 | 74,927 |
| Other roles | 0 | 0 |
| Nonblank dialogue records | 63,116 | 66,648 |
| Words in extracted text fields | 9,615,182 | 10,211,135 |
| Characters | 62,374,264 | 66,575,475 |
| Estimated tokens at 3 characters per token | 20,791,421 | 22,191,825 |

The later snapshot contains 10 new conversations and additions to three existing ones. All 102,171 prior record keys retained the same role and content. The 5,668 additional records include 1,740 user records and 3,928 assistant records. By type they include 3,532 dialogue records, 1,738 recap records and 398 thought records. Extracted text increased by 595,953 words. These differences span the snapshots rather than ten complete calendar days.

## Image retrieval in the second snapshot

- 3,056 of 3,473 user image references resolved. The other 417 have no verified file match.
- 2,940 unique files and 116 additional submissions account for the 3,056 resolved references.
- 427 of 2,940 files triggered dog detection. 1,358 of 2,940 had a contextual cue somewhere in their submissions. Standalone textual mention frequency remains unverified.
- 326 of 2,940 unique files met both conditions (11.1%). They account for 350 of 3,056 submissions, including 24 repeats.
- From March 1 onward, 317 of 2,773 unique files met both conditions (11.4%). These account for 341 of 2,886 resolved submissions.
- The owner marked 18 of the first 20 candidate images reviewed as Emily. The other two were marked Other. The final verified count remains unknown.

## Second pass · completed owner review

The December 6 and December 16 ZIPs passed CRC checks. All 3,280 and 3,523 manifest entries respectively were present at the listed byte sizes. The extra entry in each ZIP was the manifest itself. These checks support download integrity. They cannot establish whether the service included every attachment.

We examined paths outside the first set of resolved files across the two exports. Of 288 readable image files, 276 had distinct SHA-256 hashes. All 276 were reviewed. Groups A–C cover 236 files absent from the first index. Group D contains 40 files with different paths but identical bytes to images already in the index.

| Review group | Reviewed | Emily | Other |
|---|---:|---:|---:|
| A · June and July library uploads | 65 | 0 | 65 |
| B · Dog detected in additional files from other months | 27 | 11 | 16 |
| C · No dog detected in additional files from other months | 144 | 18 | 126 |
| D · Files already indexed | 40 | 13 | 27 |
| **Total** | **276** | **42** | **234** |

### What the detector missed

| Vision result for the 236 additional files | Emily | Other | Total |
|---|---:|---:|---:|
| Dog detected | 11 | 16 | 27 |
| No dog detected | 18 | 191 | 209 |
| **Total** | **29** | **207** | **236** |

The detector missed a dog in 18 of the 29 additional images showing Emily (62.1%). The owner’s Other label can include other dogs. It does not establish an animal detection error. Four further misses occurred among the 13 Emily images in D. This gives 22 missed detections among the 42 Emily images in the second review, including the repeats.

### Reconciling the two reviews

The first index contained 2,940 distinct files. The second scan added 236 distinct files, bringing the combined inventory to 3,176. Only the first set had verified message links. The sets of **files** overlapped by 40, while the sets of **owner ratings** overlapped by one. The owner marked that image as Emily both times.

| Reviewed files after matching by SHA-256 | Reviewed | Emily | Other |
|---|---:|---:|---:|
| First-pass shortlist of 326 candidates | 27 | 25 | 2 |
| Other files in the first index | 32 | 5 | 27 |
| Additional files outside the first index | 236 | 29 | 207 |
| **Distinct reviewed files** | **295** | **59** | **236** |

The first 20 ratings and the second 276 ratings yield 295 distinct reviews. The 18 and 42 positive labels yield 59 distinct confirmations. Of these, 25 were already in the original shortlist, five were outside it and 29 were outside the original index. The 299 remaining shortlist candidates have no owner rating. The selection was uneven, so 59 is a verified minimum for the combined inventory. It cannot be extrapolated to an archive-wide prevalence.

### Summer coverage

June and July accounted for 326 submissions. Only 10 resolved directly. The remaining 316 point to 314 distinct identifiers absent from the file paths in both exports. No reliable alternative link was established. The owner found no Emily in the one additional June file or 64 additional July files. These months refer to library upload time. They cannot fill the gaps in the message timeline. The same rule applies to the other 171 additional files.

## Monthly coverage

The denominator is unique resolved files in each period. Submissions and unresolved references are separate counts. Blank rates indicate insufficient coverage. Months with no observed image references are omitted. The first three observed months precede the arrival month.

| Period | Resolved submissions | Unresolved | Unique files | Candidates | Share |
|---|---:|---:|---:|---:|---:|
| Oct 2025 | 1 | 0 | 1 | 0 | 0% |
| Nov 2025 | 11 | 0 | 11 | 0 | 0% |
| Jan 2026 | 1 | 0 | 1 | 0 | 0% |
| Feb · transition | 157 | 0 | 155 | 9 | 5.8% |
| Mar | 287 | 0 | 280 | 55 | 19.6% |
| Apr | 374 | 0 | 365 | 39 | 10.7% |
| May | 330 | 13 | 322 | 81 | 25.2% |
| Jun | 4 | 167 | 4 | 3 | — |
| Jul | 6 | 149 | 6 | 0 | — |
| Aug | 404 | 0 | 391 | 25 | 6.4% |
| Sep | 400 | 88 | 375 | 45 | 12.0% |
| Oct | 338 | 0 | 330 | 33 | 10.0% |
| Nov | 438 | 0 | 420 | 21 | 5.0% |
| Dec · through the 15th | 305 | 0 | 288 | 15 | 5.2% |

July’s zero applies only to the six resolved files. It cannot establish that Emily was absent that month.
