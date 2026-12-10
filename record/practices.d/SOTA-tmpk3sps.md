---
status: Proposed
promote_when: >-
  A second group, with one fixed-resolution encoder and one checkpoint,
  comparing a single resize against equal crops encoded separately on
  text-reading benchmarks (DocVQA, InfoVQA, ChartQA or OCR-heavy sets),
  reporting the image tokens and latency each costs, with more than one
  evaluation seed or prompt set; ideally with a third arm at the same token
  budget spent on a native-resolution encoder, which is the alternative
  the field moved to. What would not satisfy it: a model report that ships
  tiling and compares itself with an earlier generation, or a tiling gain
  reported without the token count it bought.
consensus: unreplicated
consensus_note: >-
  One table from one lab (LIT-868, Table 8), one checkpoint per size, one
  evaluation each. The method is LLaVA-1.5-HD's (LIT-tmp8ky9c), skimmed
  for §3.4 and Appendix A.1 (NOTE-tmp2zl7j) and not read in full. Wide use of tiling in open vision-language models is adoption,
  not evidence (DP-005), and the same lab's next generation dropped it for
  a variable-resolution encoder with a token budget (LIT-864), which is
  not evidence against it either.
title: 'When a fixed-resolution vision encoder must read text in non-square or high-resolution images, cut each image into equal crops at inference and encode every crop'
version: 1
tags:
- multimodal-learning
- vision-and-graphics
- representation-and-encoding
- inference-optimization
date: '2026-12-10'
source:
# LIT-868 (Gemma 3) Table 8 is the controlled toggle: the same checkpoint,
# at 4B and 27B, evaluated with and without Pan & Scan.
- LIT-868
introduced_by:
# LLaVA-1.5-HD (LIT-tmp8ky9c, §3.4 of its v2, May 2024) splits the image into
# encoder-sized crops and encodes each separately, which is this instruction
# with a downsampled global view added and the grid trained in. Gemma 3
# (LIT-868) says it took "inspiration from LLaVA (Liu et al., 2024)", but its
# reference for that is the original LLaVA paper, which has no crops.
- LIT-tmp8ky9c
implementations:
- Gemma 3 (4B, 12B, 27B), as Pan & Scan
summary: >-
  Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md). Gemma 3's SigLIP-based encoder sees 896 ×
  896 pixels, so a tall document or a wide chart is squashed and its text
  becomes unreadable. Pan & Scan cuts such an image into equal
  non-overlapping crops covering it, resizes each to 896 × 896 and encodes
  each separately, at inference only. On the same checkpoint it added 8.2
  and 4.8 points of DocVQA and 12.9 and 17.0 of InfoVQA at 4B and 27B, and
  under 2 points of TextVQA. Single evaluations; the token cost is not
  reported.
---
<!-- inactive-ok-file: LIT-tmp8ky9c, NOTE-tmp2zl7j, SOTA-398, SOTA-tmp9lmz9 — Deferred/Proposed/Skimmed; cited as related work, its status noted where it bears -->

# SOTA-tmpk3sps: When a fixed-resolution vision encoder must read text in non-square or high-resolution images, cut each image into equal crops at inference and encode every crop

## What to do

If your vision-language model has an encoder trained at one square
resolution, and the task needs it to read text or find small objects in
images that are not square or are much larger than that resolution:

1. At inference, segment the image into non-overlapping crops of equal
   size that together cover it.
2. Resize each crop to the encoder's resolution and encode it separately,
   so the language model sees every crop's tokens.
3. Apply it only when the image needs it (aspect ratio or size past a
   threshold), and cap the number of crops; each crop costs a full image's
   tokens.

Gemma 3 calls this Pan & Scan and treats it as an inference-time switch
that "can be disabled for faster inference" ([LIT-868](../literature.d/LIT-868.md), §2.1). No training
change is needed.

## Why

**Squashing to a square destroys exactly what reading needs.** [LIT-868](../literature.d/LIT-868.md)'s
encoder works at 896 × 896, and its report says that non-square and
high-resolution inputs come out with "unreadable text, or small objects
disappearing" (§2.1). Cropping keeps each region near its native aspect
ratio and resolution.

**The cut is LLaVA-1.5-HD's.** LLaVA-1.5 ([LIT-tmp8ky9c](../literature.d/LIT-tmp8ky9c.md), §3.4 and Appendix
A.1, added in its v2) first split a high-resolution image into crops at the
encoder's own resolution, encoded each separately and merged the features,
so that a CLIP encoder limited to 336 pixels could take larger images
without interpolating its positional embeddings. It also appended a
downsampled view of the whole image and trained with the grid. Pan & Scan
is the same cut, without the global view, applied at inference only.
LLaVA-1.5's own ablation of that view, at 7B with one run and trained
with the grid, found it helped: GQA 62.9 to 63.8, MME 1425.8 to 1497.5,
MM-Vet 31.9 to 35.1 (§3.4, [NOTE-tmp2zl7j](../notes.d/NOTE-tmp2zl7j.md)). Whether Pan & Scan would gain
from a whole-image view as well is untested.

**The toggle is clean, and the gain is where text is.** [LIT-868](../literature.d/LIT-868.md)'s Table 8
evaluates the same checkpoint with and without Pan & Scan, 4-shot on the
validation sets:

| | DocVQA | InfoVQA | TextVQA |
|---|---|---|---|
| 4B | 72.8 → 81.0 (+8.2) | 44.1 → 57.0 (+12.9) | 58.9 → 60.8 (+1.9) |
| 27B | 85.6 → 90.4 (+4.8) | 59.4 → 76.4 (+17.0) | 68.6 → 70.2 (+1.6) |

InfoVQA, whose infographics are tall and dense, gains most; TextVQA,
mostly natural photographs with a little scene text, gains least. That is
the pattern the mechanism predicts: the benefit scales with how much the
square resize distorted the image. The 27B gain on DocVQA is smaller than
the 4B gain and on InfoVQA larger, so model size does not make the
crops unnecessary.

**The same direction from a different method.** SigLIP 2's NaFlex
variant, which keeps native aspect ratio instead of tiling, beats the
square variant on OCR, document and screen retrieval, most at short
sequence lengths ([LIT-745](../literature.d/LIT-745.md)). That supports the diagnosis (the square
resize is what hurts), not this particular cure.

## Conditions

- **Single evaluations, one lab.** One checkpoint per size, one 4-shot
  run per benchmark, no variance. The InfoVQA gains are large enough that
  noise is not the issue; the TextVQA gains are not.
- **The cost is not reported.** Each crop is encoded to a full image's
  tokens (256 in Gemma 3), so the language model's input grows with the
  crop count. [LIT-868](../literature.d/LIT-868.md) gives neither the crop counts used nor the latency,
  so the gain per token is unknown.
- **The table is not described consistently.** The text calls Table 8
  "our 27B IT model"; the caption says "a pre-trained checkpoint" and the
  table also has a 4B. Which checkpoint was toggled does not change the
  comparison, which is within one checkpoint either way.
- **A patch on a fixed-resolution encoder, not a design goal.** If you are
  choosing the encoder, an encoder that takes variable resolution and
  aspect ratio ([SOTA-398](SOTA-398.md) for pretraining one) removes the problem instead
  of working around it. Gemma 4 did that, with a per-image token budget
  and no Pan & Scan ([LIT-864](../literature.d/LIT-864.md)), and compared itself with Gemma 3 27B with
  Pan & Scan; that is a cross-generation comparison and says nothing about
  tiling.
- **Crops see no context across their boundaries.** Text or objects cut by
  a crop edge are split between two encodings. [LIT-868](../literature.d/LIT-868.md) does not measure
  this, and its crops do not overlap.

## Relation to the record

The pretraining-side choice is [SOTA-398](SOTA-398.md) (aspect-preserved images at
sampled resolutions). The encoder-resolution choice that comes before this
one is [SOTA-tmp9lmz9](SOTA-tmp9lmz9.md): a higher-resolution encoder helps reading even at a
fixed token count, and this practice is what to do when the encoder you
have is fixed.

## Source

Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3 Technical Report, §2.1 and §5.5,
Table 8. Read as [NOTE-442](../notes.d/NOTE-442.md).

## Known implementations

- Gemma 3 4B, 12B and 27B (Pan & Scan, inference only)
