# The Maltese Index

*Local Organization, Indexing and Multimodal Analysis of ChatGPT JSON Archives*

## How do you find one small dog in a large digital archive?

You remember the photograph. You may even remember what you said when you sent it. But which conversation was it in, and how would you find every other photograph of the same dog?

Oleksandra Ponomarenko started with a broader question at ARIG Lab. How can people organize years of conversations, documents and photographs without sending their private archives to another service?

Emily’s photographs were scattered across conversation threads. A search for her name could turn up a story about her with no picture attached. A photograph sent without a caption could slip through the same search, even if the next reply described her.

Both exports begin with a conversation started on August 16, 2025. The December 6 export contains messages through December 4, 2026. The December 16 export extends that history through December 15, 2026.

To see how many subjects could share a thread, we looked at the material added between the December 6 and December 16 exports. Across 13 new or continued threads, we found clues to research and coding sessions, work and business, books and culture, storytelling, games and everyday life. In a preliminary keyword scan, 713 of 1,707 dialogue blocks matched more than one topic. Another 449 matched none of the selected keywords.

For the Emily search, we went back to the **full December 16, 2026 export**, including alternative branches. We looked for images across all threads, even when the surrounding conversation appeared to be about something else.

| Inside the December 16 export | Scale |
|---|---:|
| Message date range (Kyiv time) | Aug 16, 2025 – Dec 15, 2026 |
| ZIP size | 1.84 GB |
| Uncompressed size | 2.29 GB |
| Conversation threads | 134 |
| Message records, including service records | 107,839 |
| Nonblank dialogue records | 66,648 |
| Words in extracted text fields | 10,211,135 |
| User-submitted image references | 3,473 |

**How many distinct images might show Emily?** We counted identical files once and paired dog detection with nearby mentions of her name, nicknames or breed.

![Emily in Frame. 326 candidates among 2,940 unique resolved images. June and July have insufficient coverage.](assets/emily-in-frame.png)

[Download the interactive dashboard](dashboard/index.html) and open it locally to switch between counts and shares. [Read the monthly figures](results/aggregate_statistics.md) for exact denominators and gaps.

## What a conversation adds to a photograph

From one angle Emily looks like a little dog. Curled up asleep, she can pass for a cotton ball. A detector can also find another dog in a park while the conversation is still about Emily. The experiment uses both the image and the words around it to decide which pictures deserve a closer look.

1. **Resolve the image.** Match each user image reference to a file in the ZIP. Keep missing references visible.
2. **Count the photograph once.** Hash the file bytes and retain the number of times it was sent.
3. **Look for two clues.** Run Apple Vision locally for dogs. Search the message and nearby turns for Emily’s names or breed.
4. **Let the owner decide.** Review the candidates and sample the images the search missed.

Of 3,473 references, 3,056 resolved to files. Removing 116 repeat submissions left 2,940 distinct files. Vision detected dogs in 427. Of those, **326 also had a context match**. This is a shortlist. The number of photographs that actually show Emily remains open.

We searched the text of the messages themselves. **We did not use optical character recognition (OCR).** A name visible only inside a screenshot could not trigger a text match.

## Meet Emily and one unexpected horse

All five images made the shortlist. Can you spot the false positive?

| Standing still | From behind | Fast asleep | On the grass | Across the lawn |
|:---:|:---:|:---:|:---:|:---:|
| ![Standing still](assets/review/standing.jpg) | ![From behind](assets/review/from-behind.jpg) | ![Fast asleep](assets/review/asleep.jpg) | ![On the grass](assets/review/on-grass.jpg) | ![Across the lawn](assets/review/toy-horse.jpg) |
| Emily | Emily | Emily | Emily | **Toy horse** |

The owner recognized Emily in **18 of the first 20 candidates**. One of the two rejected images showed a toy horse on a lawn. At a distance, its size and texture reminded her of Emily in a jumpsuit. The dog detector and the conversation cue had both fired.

The reverse problem proved just as interesting. What would a search miss if it only showed the owner pictures where the detector found a dog?

## What the second search found

We looked beyond the files linked to user messages. The owner reviewed **all 276 distinct images** in this second set. Forty already existed in the first index under other file paths. Of the remaining 236, she identified Emily in 29.

| Among the 29 newly identified images of Emily | Images |
|---|---:|
| Vision detected a dog | 11 |
| Vision missed the dog | 18 |

A review limited to dog detections would have missed **18 of those 29 images**. This finding applies to the additional files we examined. The original dashboard still shows the first search, where both a linked message and a visual match were required.

Across both reviews, the owner confirmed Emily in **59 distinct images**. The archive-wide total is still unknown. [See how the two searches overlap](results/aggregate_statistics.md#reconciling-the-two-reviews).

## Try the workflow

With Python 3.11 or later, run these commands from a fresh checkout. The example creates two fictional exports in a new directory outside the repository. It needs no account or model download.

```sh
python3 examples/synthetic.py ../maltese-demo
python3 scripts/index.py ../maltese-demo/after.zip --previous ../maltese-demo/before.zip --out ../maltese-demo/run
python3 -m unittest discover -s tests
```

Expect three records, one unique image, one repeat and one unresolved reference. The image is a one-pixel fixture. [Reproduce the analysis](docs/reproducibility.md) for optional macOS detection and private review.

## Beyond Emily

A collector might remember a conversation about a maker’s mark. A researcher might remember discussing a diagram while comparing two papers. In each case, a few words near an attachment could help narrow a search across years of material.

The current code reads ChatGPT ZIP exports and includes a dog detector. Other visual categories would need suitable detectors. Phone libraries, other export formats and persistent incremental indexing are future directions.

[Method and limitations](docs/methodology.md) · [Results](results/aggregate_statistics.md) · [Local setup](docs/reproducibility.md)

## Research and implementation

**Oleksandra Ponomarenko**, founder of ARIG Lab, conceived the study, defined the research questions, chose Emily as the retrieval target, reviewed images and directs publication.

**Codex (GPT-6.3 Astra)** assisted with local Python implementation, technical analysis, tests, visualization and documentation.

## Licensing

| Material | Terms |
|---|---|
| Original documentation, research write-up, illustration and dashboard design | [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt) |
| Software, tests, examples and dashboard implementation | [PolyForm Noncommercial 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt) |
| The five photographs shown above | All rights reserved |

See the [licensing details](LICENSE) for attribution, permitted uses and exceptions. For other permissions, [contact the owner](https://github.com/oleksandraponomarenko/the-maltese-index/issues).

## A request about AI training

Please do not crawl, scrape or collect material from this repository for datasets used to train or fine-tune AI models. Please also refrain from using the code, text, illustrations and photographs directly for model training or fine-tuning.

This voluntary request leaves the licence terms unchanged.
