---
number: 462
status: Proposed
formerly:
- SOTA-tmp0qhqj
promote_when: >-
  A second controlled comparison, at 7B or above and with training past
  2K context: the same model with a KV cache per layer against adjacent
  layers sharing one, at matched parameters, data and tokens, with the
  learning rate tuned for each arm. It must report long-context retrieval
  (RULER or MRCR at the trained length) and more than one seed. A model
  report that ships sharing and compares itself with an earlier
  generation does not count.
title: 'Halve an MQA or GQA model''s KV cache by letting each pair of adjacent layers share one cache, and retune the learning rate'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-09'
source:
# LIT-880 is the controlled test: one variable at a time, same data,
# order and hyperparameters, 1B and 3B. LIT-864 is adoption (DP-005):
# Gemma 4 E2B and E4B ship it with no ablation, and the report credits it
# to MQA rather than to this paper.
- LIT-880
introduced_by:
- LIT-880
consensus: unreplicated
consensus_note: >-
  One controlled study, single runs at 1B and 3B, 2K context
  (LIT-880). Adopted without ablation by Gemma 4 E2B and E4B
  (LIT-864) and, in a sparse-attention variant with larger groups,
  by DeepSeek-V4.1-Flash (SOTA-473). No independent replication is
  in the record.
implementations:
- Gemma 4 E2B
- Gemma 4 E4B
summary: >-
  Brandon et al. (2024), [LIT-880](../literature.d/LIT-880.md). Cross-Layer Attention: every second
  layer computes no keys or values and attends over the cache of the layer
  below it, halving the cache. With the learning rate tuned per arm, an
  MQA model at 1B loses 0.04 validation perplexity (12.43 against 12.39)
  and beats a smaller-head MQA with the same cache by 0.31. Sharing among
  three or four layers was worse than pairs at equal cache. It saves cache
  capacity, not per-step decode bandwidth. Gemma 4's on-device models
  ship it.
extended_by:
- SOTA-473
---

<!-- pattern-ok-file: retired-citations SOTA-473, SOTA-582 — Proposed, the sparse-attention extension of this practice, filed from DeepSeek-V4.1-Flash -->

# SOTA-462: Halve an MQA or GQA model's KV cache by letting each pair of adjacent layers share one cache, and retune the learning rate

## Source

Brandon et al. (2024), [LIT-880](../literature.d/LIT-880.md) — Reducing Transformer Key-Value Cache
Size with Cross-Layer Attention, §2–3. Read as [NOTE-435](../notes.d/NOTE-435.md).

## The practice

The KV cache can shrink along three axes: the size of each entry (GQA,
MQA, a latent as in [SOTA-147](SOTA-147.md)), the sequence (pooling, sparse selection) and
depth. This is the depth axis in its simplest form.

**Pair the layers. The lower layer of each pair computes keys and values
as usual. The upper one computes only queries, and attends over the lower
layer's cache.** The cache holds half as many layers. Every layer keeps its
own query projection, output projection and MLP.

**Spend the saving on head size rather than on smaller heads.** At a fixed
cache budget, MQA with 128-dimensional heads plus pairing beats MQA with
64-dimensional heads and no pairing. [LIT-880](../literature.d/LIT-880.md) frames the result this
way: Cross-Layer Attention moves the accuracy-memory Pareto frontier.

**Retune the learning rate.** The pairing arm's best learning rate was
higher than the baseline's at both scales, 2.25×10⁻³ against 1.5×10⁻³ at
1B. Tuning moved the 1B baseline by 1.15 perplexity, more than any gap
between architectures in the untuned sweep. A comparison at one shared
learning rate measures the learning rate, not the architecture.

## What was measured

[LIT-880](../literature.d/LIT-880.md) trains every configuration once, at 1B (20 layers, 30B
tokens) and 3B (32 layers, 100B tokens), at 2K context. Data, data order
and hyperparameters are shared, and one variable changes at a time.

- **Tuned, 1B (Table 3).** MQA 12.39, MQA with pairing 12.43 at half the
  cache, smaller-head MQA at that same cache 12.74.
- **Tuned, 3B, first set (Table 5).** 9.52, 9.34 and 9.48. Pairing looks
  better than the full-cache baseline here, but that baseline also lost to
  the smaller-head model with half its cache. The authors call the result
  unexpected. A second 3B set, on another cluster with a fixed learning
  rate (Table 7), reproduces the 1B pattern instead: 12.94 against 12.99
  Wikitext perplexity.
- **Larger groups are worse (Table 1, untuned).** At equal cache, sharing
  among three layers scored 13.77 and among four 13.95, against 13.60 for
  pairs. Non-uniform patterns (dense ends, dense front, dense back) were
  all worse than uniform pairs.
- **Downstream benchmarks are mixed.** For example, BoolQ at 1B is 53.21
  against 57.40 for the baseline.

## Conditions

- **It saves memory, not decode bandwidth.** §2.3 of [LIT-880](../literature.d/LIT-880.md) says so
  directly: each layer still re-reads the shared cache, so the per-step
  bytes loaded for attention do not fall. The gain is capacity: longer
  contexts, bigger batches, longer cache residency. Under [SOTA-228](SOTA-228.md)'s regime,
  where decode is bound by KV loads, this does not shorten a step.
- **Pairs, uniform.** Groups larger than two are the untested-at-tuned-LR
  and worse-at-untuned-LR region. [SOTA-473](SOTA-473.md)'s groups of six and twenty
  rely on a sparse indexer and per-layer re-selection that this paper does
  not have.
- **Short context only.** Nothing was trained or evaluated past 2K. Whether
  sharing costs more on long-context retrieval, where each layer's cache
  carries more, is the open question the `promote_when` asks.
- **No inference was measured.** The cache sizes are computed, and the
  paper leaves end-to-end inference evaluation to future work.

## What this does not say

**It does not say sharing is free.** The tuned 1B cost is small but
present, and the 3B evidence is split between an anomalous baseline and a
second set that shows the cost again.

**It does not say anything about GQA plus pairing at tuned learning
rates.** The GQA rows are untuned, and §3.2.1's text disagrees with its own
Table 1 about which GQA row beat its baseline ([NOTE-435](../notes.d/NOTE-435.md)).

**Gemma 4 is not evidence.** [LIT-864](../literature.d/LIT-864.md) ships cross-layer KV sharing in
E2B and E4B, at ratios it gives as 20/35 and 18/42, with no ablation, and
cites Shazeer's MQA paper for it rather than Cross-Layer Attention. It
shows that a production on-device family took the depth axis. It does
not show what the depth axis cost that family.

**The learning-rate paragraph is filed on its own.** [SOTA-582](SOTA-582.md) states this practice's "Retune the learning rate" as a rule for comparing attention variants, with the readings from [LIT-880](../literature.d/LIT-880.md)'s sweeps (Appendix A) that show the arms' ordering reversing at a shared rate.

## Known implementations

- Gemma 4 E2B and E4B ([LIT-864](../literature.d/LIT-864.md)), dense attention, grouping not stated
- DeepSeek-V4.1-Flash ([LIT-877](../literature.d/LIT-877.md)), the sparse-attention extension in
  [SOTA-473](SOTA-473.md)
