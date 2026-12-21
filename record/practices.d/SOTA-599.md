---
number: 599
status: Deferred
formerly:
- SOTA-tmpvu8ii
promote_when: >-
  A controlled comparison at one model size: the same backbone, data and
  tokens trained once with a pretrained vision (and audio) encoder and
  once with linear projections of raw patches (and frames), evaluated on
  document reading and on general vision and audio benchmarks at several
  image-token budgets, with the encoder's compute and memory reported.
  What would not satisfy it: an encoder-free model compared with encoder
  models of other sizes, as in the one report the record holds, or a
  model report that ships either design.
consensus: unreplicated
consensus_note: >-
  One model, from one lab (LIT-864, Gemma 4 12B), with no encoder-equipped
  12B trained beside it. The measured part is the encoder-free model's
  behaviour across image budgets next to its encoder-equipped siblings of
  other sizes, which the report does not discuss. Encoder-free
  vision-language models from other groups exist but are not in the
  record.
title: "Replace a multimodal model's vision and audio encoders with linear projections of raw patches and frames only if documents will be read at a high image-token budget"
version: 1
tags:
- multimodal-learning
- model-architecture
- representation-and-encoding
- vision-and-graphics
date: '2026-12-10'
source:
# LIT-864 (Gemma 4) §2.3 describes the encoder-free 12B; Tables 6 and 12
# give its vision scores at 1,120 and 280 image tokens beside the encoder
# models', and Table 8 its audio scores. No ablation.
- LIT-864
introduced_by:
# The record holds no earlier statement of the encoder-free design for a
# vision-language model. Gemma 4 is where it enters the record.
- LIT-864
implementations:
- Gemma 4 12B
summary: >-
  Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md). Gemma 4's 12B has no vision or audio
  encoder: one 35M linear map of 48 × 48 pixel patches, plus 2D coordinate
  embeddings, replaces a 550M ViT, and a linear map of raw 40 ms audio
  frames replaces a 305M conformer. At 1,120 image tokens its document
  scores sit near the encoder-equipped 26B MoE's (InfographicVQA 88.4
  against 89.3). At 280 tokens it falls to 58.7, a 29.7-point loss where
  the encoder models lose 9.2 to 19.3, and its OmniDocBench edit distance
  rises from 0.164 to 0.408. One model; nothing trained beside it.
---
<!-- pattern-ok-file: retired-citations SOTA-436 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-599: Replace a multimodal model's vision and audio encoders with linear projections of raw patches and frames only if documents will be read at a high image-token budget

## What to do

If you are building a multimodal model of moderate size and want to drop
the separate pretrained encoders (to train one network end to end and
avoid serving several):

1. Embed images as raw pixel patches through one linear map ([LIT-864](../literature.d/LIT-864.md)
   uses 48 × 48 × 3 patches), add 2D coordinate positional embeddings and
   a LayerNorm; embed audio as raw frames through one linear map (40 ms
   at 16 kHz, 640 samples), with no positional encoding.
2. Train the whole model from scratch on the multimodal data.
3. **Serve document and infographic reading at a high image-token
   budget.** At a low budget, expect it to fall much further than an
   encoder model would.

## Why it is Deferred

**The design is unablated.** [LIT-864](../literature.d/LIT-864.md) trains its 12B encoder-free from
scratch and trains no 12B with encoders. The report's claims for the
design, that it removes the separate encoders and reduces "memory
fragmentation" (§1), are about serving and are not measured. Its claim
that "competitive audio-text performance can be achieved without a
dedicated audio encoder" (Table 8) rests on the 12B's audio scores
alone; set beside the encoder-equipped E4B, the 12B is close (FLEURS
English word error rate 0.063 against 0.065; CoVoST ja→en BLEU 26.4
against 25.5), with nearly three times E4B's backbone. So the record cannot say
what the encoders were worth at 12B.

**The measured part is the cost at low image budgets.** [LIT-864](../literature.d/LIT-864.md) reports
every model's vision scores at the maximal budget of 1,120 image tokens
(Table 6) and at 280 (Table 12, appendix):

| model | vision input | InfographicVQA 1,120 → 280 | OmniDocBench edit distance (↓) 1,120 → 280 |
|---|---|---|---|
| 31B | 550M ViT | 92.0 → 82.8 (−9.2) | 0.131 → 0.201 |
| 26B-A4B | 550M ViT | 89.3 → 77.8 (−11.5) | 0.149 → 0.269 |
| **12B** | **linear patches** | **88.4 → 58.7 (−29.7)** | **0.164 → 0.408** |
| E4B | 150M ViT | 70.0 → 54.8 (−15.2) | 0.181 → 0.307 |
| E2B | 150M ViT | 63.9 → 44.6 (−19.3) | 0.290 → 0.496 |

At 1,120 tokens the 12B is within a point of the 26B MoE on
InfographicVQA. At 280 it is under 4 points above E4B, a model with about
a third of its backbone, and its OmniDocBench distance is worse than
E4B's. On the reasoning benchmarks the drop is small and like its
siblings' (MMMU Pro 69.1 → 67.7, MATH-Vision 79.7 → 76.7), so the
collapse is specific to reading dense text.

**The comparison roughly holds pixels fixed.** An encoder model's soft
token pools 3 × 3 patches of 16 pixels, 48 pixels on a side, the same as
the 12B's patch, so if the 12B's budget counts its patches, both see the
same pixels per token ([NOTE-427](../notes.d/NOTE-427.md)'s reading; the report does not discuss
it). A ViT can summarise a cell from its neighbours before pooling; a
linear patch embedding sees only its own 48 × 48 pixels. That is a
plausible reason, and it is untested.

## Conditions

- **One model, against siblings of other sizes.** The 12B differs from
  every encoder model in backbone size, and from the two largest in
  architecture (the 26B is a MoE) and in whether it saw audio in
  pretraining. Every comparison in the table above is between different
  models.
- **Thinking mode, one evaluation each.** Tables 6 and 12 report the
  instruction-tuned models with thinking on; no variance.
- **Not a statement about scale.** [LIT-864](../literature.d/LIT-864.md) chose the 12B for this and kept
  encoders at 26B and 31B, and gives no reason. Nothing says whether the
  low-budget collapse shrinks or grows with size.
- **Not the ViT argument.** A ViT itself embeds patches linearly ([LIT-587](../literature.d/LIT-587.md))
  and lets its transformer do the rest. The question here is whether a
  language-model backbone trained on multimodal data can stand in for a
  separately pretrained vision transformer, and the record has one
  unablated answer.

## Relation to the record

[SOTA-436](SOTA-436.md) is the other answer to large inputs: route them through
cross-attention into a small latent array, so depth does not scale with
input size. The encoder-free design does the opposite, putting every patch
into the backbone's sequence, which is why the image-token budget decides
its cost and, on this evidence, its reading quality.

## Source

Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md) — Gemma 4 Technical Report, §2.3, Tables 6, 8
and 12. Read as [NOTE-427](../notes.d/NOTE-427.md).

## Known implementations

- Gemma 4 12B
