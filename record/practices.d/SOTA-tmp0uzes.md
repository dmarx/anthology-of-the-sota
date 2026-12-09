---
status: Proposed
promote_when: >-
  A second lab, or the same comparison with run-to-run variance: a
  learned-indexer sparse attention model with an indexer in every layer
  against one in four or fewer, at matched data and steps, scored on
  long-context retrieval (RULER, MRCR) at 128K or more, with several seeds
  per arm so that a gap of under a point can be told from noise. A trained
  arm at one in eight would settle where the floor is.
title: 'In a learned-indexer sparse attention, run the indexer in a minority of layers and let the others reuse the nearest earlier top-k; train for it, or search for which layers keep one'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-09'
source:
- LIT-tmp78mbj
introduced_by:
- LIT-tmp78mbj
consensus: unreplicated
consensus_note: >-
  One paper, one 30B model trained, one 744B model training-free, single
  runs (LIT-tmp78mbj). DeepSeek-V4.1-Flash (LIT-tmpqqtcd) ships the same
  reuse inside its shared-cache groups, without an ablation of its own;
  that is adoption (DP-005).
implementations:
- DeepSeek-V4.1-Flash (Reuse layers)
summary: >-
  Bai et al. (2026), [LIT-tmp78mbj](../literature.d/LIT-tmp78mbj.md). Adjacent layers' top-k selections
  overlap heavily, so most layers can skip the indexer. On a 30B DSA
  model, keeping one indexer in four costs 0.4 long-context points with
  training (50.6 against 51.0) or 0.3 with a greedy layer search and no
  training (49.9 against 50.2). Evenly spaced and untrained, it costs 7.2.
  Measured end to end at 200K: 1.82× prefill, 1.48× decode. Each layer
  keeps its own cache; only the selection is shared.
extended_by:
- SOTA-tmpih9oi
---

<!-- inactive-ok-file: SOTA-tmpih9oi — Proposed, named as a practice this document bears on or sits beside -->
# SOTA-tmp0uzes: In a learned-indexer sparse attention, run the indexer in a minority of layers and let the others reuse the nearest earlier top-k; train for it, or search for which layers keep one

## Source

Bai et al. (2026), [LIT-tmp78mbj](../literature.d/LIT-tmp78mbj.md) — IndexCache: Accelerating Sparse
Attention via Cross-Layer Index Reuse. Read as [NOTE-tmpbzccl](../notes.d/NOTE-tmpbzccl.md).

## The practice

DeepSeek Sparse Attention ([SOTA-138](SOTA-138.md)) gives every layer a small indexer
that scores every earlier token and picks the top 2,048 for attention.
The indexer stays quadratic. On [LIT-tmp78mbj](../literature.d/LIT-tmp78mbj.md)'s 30B model it is about 27%
of prefill latency at 10K tokens and about 81% at 200K.

**Keep the indexer in a few layers. Let each other layer reuse the
top-k of the nearest earlier layer that has one.** Every layer still
keeps its own KV cache and its own attention; only the choice of which
tokens to attend to is shared. The bet is that adjacent layers want much
the same tokens, and [LIT-tmp78mbj](../literature.d/LIT-tmp78mbj.md) measured that: adjacent layers' top-k
sets overlap 0.7 to 1.0 at 200K, while early and late layers overlap 0.4
or less.

**Choose the kept layers one of two ways.**

- **Retrofitting without training:** search for them. A greedy search
  on language-model loss keeps the layers whose removal hurts most, and
  these cluster early. Evenly spaced layers do much worse untrained.
- **With training:** space them evenly, and train each kept indexer
  against the attention of every layer that will reuse it, not just its
  own. Dropping that cross-layer term cost 1.2 long-context points at one
  in two (49.8 against 51.6), most of it on AA-LCR (44.0 against 49.8).

## What was measured

GLM-4.7-Flash (30B-A3B, 47 layers) converted to DSA. One run per arm,
temperature 1.0. Long Avg is MRCR, GraphWalks, LongBench-v2, RULER and
AA-LCR. G&R is four general and reasoning benchmarks.

| 30B, Long / G&R | uniform | searched |
|---|---|---|
| DSA, training-free baseline | 50.2 / 74.6 | |
| 1/2, training-free | 47.4 / 74.3 | 50.3 / 74.4 |
| 1/4, training-free | 43.0 / 73.8 | 49.9 / 74.9 |
| 1/8, training-free | 35.3 / 70.0 | 46.1 / 73.7 |
| DSA, trained baseline | 51.0 / 74.2 | |
| 1/2, trained | 51.6 / 74.5 | 50.6 / 73.6 |
| 1/4, trained | 50.6 / 74.1 | |

The two DSA baselines differ by 0.8 Long Avg, which is as large as most
of the gaps the table shows. On GLM-5 (744B-A40B), training-free and
long-context only: a searched one in four scores 78.0 against DSA's
78.4, and an evenly spaced one 72.7.

**Speed, measured end to end** in SGLang on one H100 node, at one in
four: prefill 1.27× at 10K and 1.82× at 200K. Decode per request is 1.24×
and 1.48×, and 1.23–1.51× with the KV cache full. Single measurements.
The speed depends only on how many indexers are kept.

## Conditions

- **A learned-indexer sparse attention.** The reuse is of an indexer's
  top-k. Without an indexer there is nothing to skip
- **Not evenly spaced unless trained.** Untrained, even spacing costs 2.8
  points at one in two and 7.2 at one in four
- **Not chosen by similarity.** Choosing the pattern by per-layer
  similarity or overlap scored 49.8 at one in two on a three-benchmark
  average, below uniform spacing (50.7) and DSA (54.0), in [LIT-tmp78mbj](../literature.d/LIT-tmp78mbj.md)'s
  Appendix C
- **The trained arms are a conversion, not pretraining.** 1,000 warm-up
  steps and 4,000 sparse steps on SFT data at 200K. The paper says this
  "closely matches" full DSA training, without showing it
- **One in eight is the untested floor.** The search held it to −4.1
  without training. Nobody trained it

## What this does not say

**It does not say the selection can be shared at no cost.** Every gap
above is a single run, and the "searched" pattern at one in four still
lost on GraphWalks (49.6 to 47.4).

**It does not share the cache.** That is [SOTA-tmpih9oi](SOTA-tmpih9oi.md), which extends
this practice: V4.1-Flash shares the cache as well as the selection, and
lets some layers re-select. IndexCache tests neither.

## Known implementations

- DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)), whose Reuse layers take the
  previous layer's top-k inside a shared-cache group
