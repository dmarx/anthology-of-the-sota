---
number: 482
status: Proposed
formerly:
- SOTA-tmp0fhbd
promote_when: >-
  A vision transformer of ViT-B size or larger, trained to convergence on
  ImageNet-1k or larger, with queries tied to keys (and, separately, all
  three projections tied) against the untied baseline at matched data,
  schedule and tuned learning rate, with more than one seed per arm and
  a dense-prediction task beside classification. What would not satisfy
  it: more results averaged over small grids on MNIST and CIFAR, or a
  single short run on a dataset where every arm is far from converged,
  which is what the record holds now.
consensus: unreplicated
consensus_note: >-
  One paper (LIT-884), whose vision results average over small grids and
  whose one larger run (TinyImageNet, ViT-B, 20 epochs) is a single run
  per arm with every model near a third accuracy. It reports, in an
  appendix, a segmentation study by another group (Hwa et al., 2025, not
  in the record) that tied queries to keys at ViT-B size with no loss,
  built on the first author's earlier version of the idea.
title: 'To save attention parameters in a small vision transformer for image classification, tie the query, key and value projections; no tying cost measurable accuracy there'
version: 1
tags:
- vision-and-graphics
- attention-techniques
- model-architecture
date: '2026-12-10'
source:
# LIT-884 (Do Transformers Need Three Projections?) Table 3: six attention
# variants on MNIST, FashionMNIST, CIFAR-10, CIFAR-100, set anomaly
# detection and TinyImageNet; Table 2 the synthetic sequence tasks where
# tying does cost; Appendix A.3.3 the reported segmentation study.
- LIT-884
introduced_by:
# The first author's "Key-value transformer" (Borji, 2023), not in the
# record, proposed the shared query-key variant; LIT-884 is its extended
# version and the earliest statement the record holds.
- LIT-884
implementations: []
summary: >-
  Kayyam, Gopal and Lewis (2026), [LIT-884](../literature.d/LIT-884.md). In non-causal transformers
  classifying small images, tying queries to keys, keys to values, or all
  three projections averaged within 0.01 of the untied baseline over
  MNIST, FashionMNIST, CIFAR-10, CIFAR-100 and set anomaly detection
  (0.758 untied; 0.766, 0.759, 0.763 tied). On TinyImageNet with a ViT-B,
  one 20-epoch run each, all three tied variants scored at or above the
  baseline (0.331 untied, 0.381 all tied). Small models, short training,
  and tying did cost on sequence tasks that need direction.
---
<!-- pattern-ok-file: retired-citations SOTA-478, SOTA-582 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-482: To save attention parameters in a small vision transformer for image classification, tie the query, key and value projections; no tying cost measurable accuracy there

## What to do

In a non-causal vision transformer used for image classification at
small scale, you can drop one or two of the attention's three
projections:

- **Queries tied to keys** (one projection for both; the score matrix
  becomes symmetric). Best average in [LIT-884](../literature.d/LIT-884.md)'s vision table.
- **Keys tied to values** (attention returns a weighted sum of keys).
- **All three tied** (one projection). Best on TinyImageNet, worst on
  tasks that need direction (below).

Each tying removes a third of the query, key and value projection
parameters (two thirds for all three). An encoder has no KV cache, so the saving is
parameters and FLOPs, not serving memory.

## Why

**On small images, no tying cost accuracy.** [LIT-884](../literature.d/LIT-884.md)'s Table 3 averages
each variant over a grid of small configurations (embedding width 64 or
256, two or four heads, two layers, patch size 4), trained for 20 to 50
epochs:

| | MNIST | FMNIST | CIFAR-10 | CIFAR-100 | anomaly | average | TinyImageNet |
|---|---|---|---|---|---|---|---|
| untied | 0.984 | 0.885 | 0.700 | 0.430 | 0.789 | 0.758 | 0.331 |
| Q = K | 0.983 | 0.884 | 0.715 | 0.447 | 0.800 | 0.766 | 0.339 |
| K = V | 0.979 | 0.882 | 0.694 | 0.428 | 0.811 | 0.759 | 0.334 |
| Q = K = V | 0.981 | 0.884 | 0.715 | 0.423 | 0.812 | 0.763 | 0.381 |

The averages exclude TinyImageNet. On it, a ViT-B (224 pixels, patch 16,
12 layers, width 768) was trained from scratch for 20 epochs, once per
arm, and every tied variant scored at or above the untied one. A
segmentation study the paper reports from another group (Hwa et al.,
2025, Appendix A.3.3, Table 12) tied queries to keys in a ViT-B encoder
for abdominal MRI and found Jaccard 0.8727 against 0.8718 untied, with
about 8% fewer parameters; in a CvT-13 encoder it lost slightly (0.8807
against 0.8846).

**Why direction does not matter here and does elsewhere.** Tying queries
to keys makes the attention scores symmetric: token i attends to j
exactly as strongly as j to i. Classifying an image needs no order
between patches, so a symmetric map costs nothing measurable. The same
paper's synthetic sequence tasks, also non-causal, show the limit: on
Reverse and Swap, which need directional routing, all three tied fell to
0.295 and 0.307 against 0.529 and 0.524 untied, and the average over five
tasks from 0.758 to 0.651; queries tied to keys fell to 0.724 (Table 2).
Adding a fixed 2D positional encoding to the score map recovered all of
the loss for queries tied to keys (0.761) and about half of it for all
three tied (0.700).

## Conditions

- **Small, and the one larger run is far from converged.** The grid
  models are two layers deep. The TinyImageNet ViT-B reached about a
  third accuracy after 20 epochs, one run each; the 5-point lead of the
  fully tied model there is as likely to be faster early training as a
  better end point.
- **One learning rate for every arm** (10⁻³ in the grids). [SOTA-582](SOTA-582.md)
  is the reason that matters: tied and untied arms may prefer different
  rates.
- **Classification and set tasks only.** Detection, dense prediction at
  scale, and anything needing order between tokens are not tested here;
  the synthetic results say the last one costs.
- **Not for causal language models.** In [LIT-884](../literature.d/LIT-884.md)'s decoders, tying
  queries to keys cost 4.9% perplexity at 300M and saved no cache, and
  tying all three 25.4%. [SOTA-478](SOTA-478.md) says not to, and recommends only keys
  tied to values there, after cutting heads.
- **The parameter saving is small in a full model.** The attention
  projections are a minority of a ViT's parameters; tying queries to keys
  in Hwa et al.'s SETR saved about 8% of parameters and 7% of MACs.

## Source

Kayyam, Gopal and Lewis (2026), [LIT-884](../literature.d/LIT-884.md) — Do Transformers Need Three
Projections? Systematic Study of QKV Variants, §4.1–4.2, Tables 2 and 3,
Appendix A.3.3. Read as [NOTE-425](../notes.d/NOTE-425.md).

## Known implementations

-
