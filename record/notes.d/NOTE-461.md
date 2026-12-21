---
number: 461
status: Skimmed
formerly:
- NOTE-tmp2zl7j
paper: LIT-898
title: 'Improved Baselines with Visual Instruction Tuning'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for one question. LLaVA-1.5-HD, added in the paper's v2, splits an image into crops at the encoder's resolution, encodes each separately and appends a downsampled whole image, which added 0.9 GQA, 71 MME and 3.2 MM-Vet over crops alone on a 7B model; v1 has no HD variant.
---
<!-- pattern-ok-file: retired-citations LIT-898, SOTA-566 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-461: Improved Baselines with Visual Instruction Tuning

*What was read: the abstract, §3.4 (Scaling to Higher Resolutions) with
Figure 2's caption, the "Global context" paragraph and its small ablation
table, and Appendix A.1 (LLaVA-1.5-HD preprocessing), all in v2, as
extracted text with figures not rendered. Also checked: v1
(2023-10-05) contains no grid or HD variant. Not read: the design-choice
study of §3.1–3.3, the main results tables, the data mixture, the
limitations and the rest of the appendix. Read on 2026-12-10 to check
whether it states the instruction of [SOTA-566](../practices.d/SOTA-566.md) and whether it is the
LLaVA Gemma 3 cites.*

## Contribution

From what was read: in v2, a way to raise a LLaVA model's input resolution
without changing or adapting its fixed-resolution CLIP encoder.

## Key insight

Instead of interpolating a ViT's positional embeddings and fine-tuning it
at a new resolution, cut the image into pieces of the resolution the
encoder was trained for and encode each as it is.

## Key results

- Global context (§3.4, the small table beside "Global context"): on a 7B
  model, adding the downsampled whole image to the high-resolution crops
  takes GQA from 62.9 to 63.8, MME from 1425.8 to 1497.5 and MM-Vet from
  31.9 to 35.1. The authors say it helps on all three validation
  benchmarks. One run each, as far as the table shows.
- The main results for LLaVA-1.5-HD against LLaVA-1.5 were not read.

## Claims

Not filled: this is a skim.

## Method

LLaVA-1.5-HD, as Appendix A.1 describes it:

1. Pick a target resolution from a fixed set of grids of 224 × 224 cells,
   up to six cells (1×1 to 1×6, 2×2, 2×3 and their transposes), maximum
   672 × 448. The choice should preserve detail without using more cells
   than the image needs.
2. Pad the image to that resolution and split it into 224 × 224 crops.
3. Encode every crop with CLIP separately and merge the feature maps into
   one large map.
4. Remove features that cover only padding, append a row-end token to each
   row of features so the model can see the image's shape, and flatten.
5. Append the features of a 224 × 224 resize of the whole image for global
   context.

The model is trained with this input, not only evaluated with it. §3.4 says
the method avoids positional-embedding interpolation and lets the model
take any resolution.

## Bearing on the record

- [SOTA-566](../practices.d/SOTA-566.md) (cut high-resolution images into equal crops and encode
  every crop): LLaVA-1.5-HD states the instruction, with a global view and
  training added, and was set as the practice's origin in place of Gemma 3
  ([LIT-868](../literature.d/LIT-868.md)). Gemma 3's Pan & Scan omits the global view and is
  inference-only.
- Gemma 3's "LLaVA (Liu et al., 2024)" is, by its reference list, the
  original Visual Instruction Tuning paper, which was checked by search
  and mentions no cropping or grid. So this paper is not the one Gemma 3
  cites.
- The global-context ablation is a measurement [SOTA-566](../practices.d/SOTA-566.md) lacks: crops
  without a whole-image view lose something. It is from a 7B model with
  training, not a toggle at inference.

## Limitations

Not assessed beyond the sections read.

## Open questions

- LLaVA-1.5-HD against LLaVA-1.5 on text-heavy benchmarks (TextVQA, and
  any document set), with the image tokens each uses.
- Whether the grid helps without training, which is how Gemma 3 uses it.
