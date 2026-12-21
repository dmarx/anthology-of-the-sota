---
number: 514
status: Proposed
formerly:
- SOTA-tmp9lmz9
promote_when: >-
  A second group training the same language model against frozen
  encoders that differ only in input resolution, with the image token
  count held fixed by pooling, reporting text-reading benchmarks at full
  training length (not a short schedule) with more than one run per arm,
  and reporting the encoder compute each resolution costs. A result that
  also raises the token count with the resolution does not isolate this
  claim; nor does a model report that ships a high-resolution encoder.
consensus: unreplicated
consensus_note: >-
  One ablation from one lab (LIT-868, Table 7): three resolutions, one
  short-schedule 2B run per arm. That higher resolution helps reading is
  widely assumed and widely adopted; the record holds no second controlled
  measurement of it at a fixed token count.
title: 'When the model must read text in images, use a vision encoder at higher input resolution, pooled to the same number of image tokens'
version: 1
tags:
- multimodal-learning
- vision-and-graphics
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-868 (Gemma 3) §5.5, Table 7: frozen SigLIP-based encoders at 256,
# 448 and 896 pixels, each pooled to 256 tokens, one short-schedule 2B
# language model per arm.
- LIT-868
introduced_by:
- LIT-868
implementations:
- Gemma 3 (896 × 896 encoder, 4 × 4 average pooling to 256 tokens)
summary: >-
  Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md). Three frozen SigLIP-based encoders, at 256,
  448 and 896 pixels, each average-pooled to the same 256 image tokens,
  feeding a 2B language model trained on a short schedule. DocVQA went
  31.9, 45.4, 59.8; InfoVQA 23.1, 31.6, 33.7; TextVQA 44.1, 53.5, 58.0. The
  language model sees the same number of tokens in every arm, so the gain
  is the encoder's resolution, not the sequence length. One run per arm.
---
<!-- pattern-ok-file: retired-citations SOTA-251, SOTA-398, SOTA-566 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-514: When the model must read text in images, use a vision encoder at higher input resolution, pooled to the same number of image tokens

## What to do

If the vision-language model has to read documents, infographics or text
in scenes, choose (or pretrain) the vision encoder at a high input
resolution, and if the language model's sequence budget is fixed, pool the
encoder's output down to that budget rather than lowering the input
resolution to meet it. Gemma 3 runs its encoder at 896 × 896 and pools 4 ×
4 to 256 tokens per image ([LIT-868](../literature.d/LIT-868.md), §5.5).

## Why

**At a fixed token count, resolution alone moved document reading by
about 28 points.** [LIT-868](../literature.d/LIT-868.md)'s Table 7 holds the language model's input
fixed at 256 image tokens per image: the 448 and 896 encoders are
average-pooled down to it. The encoder is frozen and only the language
model is trained, a "short schedule 2B Gemma model":

| encoder resolution | DocVQA | InfoVQA | TextVQA |
|---|---|---|---|
| 256 | 31.9 | 23.1 | 44.1 |
| 448 | 45.4 | 31.6 | 53.5 |
| 896 | 59.8 | 33.7 | 58.0 |

Each doubling of resolution added 13–14 points of DocVQA. InfoVQA gained
8.5 points from 256 to 448 and 2.1 from 448 to 896, and TextVQA 9.4 and
4.5: the dense documents keep paying for resolution after the scene-text
and infographic sets have started to flatten. Pooling throws away spatial
detail after the encoder has seen it; a low-resolution input never shows
the encoder the strokes of the characters at all.

## Conditions

- **One run per arm, on a short schedule.** The absolute scores are far
  below the released models' (Gemma 3 4B reaches 72.8 DocVQA without Pan &
  Scan, Table 8), so the size of the gap at full training is not known.
  The 2.1-point InfoVQA step is within what a second run could move.
- **The encoder's cost is not reported.** Input pixels, and with them the
  encoder's patches and compute, grow with the square of the side: 896 is
  about 12× the pixels of 256. [LIT-868](../literature.d/LIT-868.md) pools so the language model's cost
  is flat, but does not report what the encoder costs. [SOTA-370](SOTA-370.md) makes the
  same point from the other side: in self-supervised pretraining,
  resolution is what costs.
- **How the three encoders were obtained is not described.** The caption
  speaks of "the effect of input image resolution on vision encoder
  pre-training", which suggests each was pretrained at its resolution;
  the report does not say how, or whether they saw the same data.
- **Text reading only.** Only reading benchmarks are reported. Whether a
  higher-resolution encoder pooled to the same tokens helps or costs on
  natural-image tasks is not measured here.
- **Square inputs.** All three arms take square images. A tall document
  squashed into a square at 896 still loses text; the inference-side fix
  for a fixed encoder is [SOTA-566](SOTA-566.md), and the pretraining-side one,
  aspect-preserved images at sampled resolutions, is [SOTA-398](SOTA-398.md).
- **Training cost can be staged.** [SOTA-251](SOTA-251.md) trains at low resolution and
  raises it only in the decay phase of the schedule, for video encoders.
  Whether that recovers the reading gain measured here is untested.

## Source

Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3 Technical Report, §5.5, Table 7.
Read as [NOTE-442](../notes.d/NOTE-442.md).

## Known implementations

- Gemma 3 4B, 12B and 27B: one 896 × 896 encoder shared across sizes,
  pooled to 256 tokens
