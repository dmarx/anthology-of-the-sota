---
status: Active
title: 'IndexCache: Accelerating Sparse Attention via Cross-Layer Index Reuse'
version: 1
tags:
- inference-optimization
- attention-techniques
- model-architecture
- analysis-and-evaluation
date: '2026-12-09'
published: '2026-03-12'
arxiv: '2603.12201'
first_author: 'Bai'
keywords:
- 'sparse-attention'
- 'deepseek-sparse-attention'
- 'lightning-indexer'
- 'cross-layer-index-reuse'
- 'top-k-selection'
- 'greedy-layer-selection'
- 'multi-layer-distillation'
- 'long-context-inference'
extends:
- LIT-142
summary: >-
  Bai et al. (2026), [ARXIV-2603.12201](https://arxiv.org/abs/2603.12201). In DeepSeek Sparse Attention, most
  layers can skip the lightning indexer and reuse the top-k of the nearest
  earlier layer that ran one. On a 30B-A3B DSA model, keeping 1 indexer in
  4 holds the long-context average (49.9 against 50.2 training-free with a
  greedy layer search, 50.6 against 51.0 trained), and serving in SGLang
  measures prefill 1.82× and decode 1.48× faster at 200K. Uniform
  interleaving without training loses 7.2 points. Single runs, no variance
  reported. Each layer keeps its own KV cache: only the selection is
  shared.
---

<!-- inactive-ok-file: SOTA-tmpih9oi — Proposed, named as a practice this document bears on or sits beside -->
# LIT-tmp78mbj: IndexCache: Accelerating Sparse Attention via Cross-Layer Index Reuse

Bai et al. (2026), Tsinghua University and Z.ai, [ARXIV-2603.12201](https://arxiv.org/abs/2603.12201),
submitted 12 March 2026. Eight authors, the first two marked as interns at
Z.ai.

## Key takeaways

- **The idea** (§3, Figure 2): DeepSeek Sparse Attention ([LIT-142](LIT-142.md)) cuts
  core attention to O(Lk), but its lightning indexer still scores every
  preceding token at every layer, O(NL²) in all. IndexCache marks each
  layer F (runs its indexer) or S (no indexer: it takes the top-k indices
  of the nearest preceding F layer). The first layer is always F. Every
  layer keeps its own KV cache and its own core attention. Only the index
  set is reused
- **Why it might work** (Appendix A): over 768 samples of 200K tokens,
  adjacent layers' top-2048 sets overlap 0.7 to 1.0, in blocks of layers.
  Early and late layers overlap 0.4 or less. On the same 30B model the
  indexer's share of latency rises with context, to about 81% of prefill at
  200K by the figure's labels
- **Training-free** (§3.1, §4.3, Table 2): pick the S layers by greedy
  search, flipping at each step the layer whose removal raises calibration
  LM loss least. On a 30B-A3B MLA model (47 layers, converted to DSA from
  GLM-4.7-Flash), keeping 1/4 of indexers gives Long Avg 49.9 against
  50.2 and G&R Avg 74.9 against 74.6. Uniform interleaving at 1/4 gives
  43.0. At 1/8 even the searched pattern drops to 46.1. A pattern chosen to
  maximize per-layer output similarity did no better than uniform (Appendix
  C)
- **Training-aware** (§3.2, §4.4, Table 3): train each kept indexer by KL
  against the attention of every layer it serves, which has the same
  gradient as distilling toward their average (Proposition 1). Converting
  GLM-4.7-Flash to DSA on 200K-context SFT data (1,000 warm-up and 4,000
  sparse steps) with this loss, uniform 1/2 reaches Long Avg 51.6 against
  a 51.0 baseline trained the same way, and uniform 1/4 reaches 50.6.
  Without the cross-layer loss, 1/2 falls to 49.8. With training, the
  greedy pattern no longer beats uniform (50.6 against 51.6)
- **Speed, measured end to end** (§4.2, Table 1): SGLang on one H100 node,
  data-parallel attention over 8 GPUs, 30B model. At 1/4 retention, prefill
  is 1.27× faster at 10K and 1.82× at 200K (19.5 s → 10.7 s). Decode for a
  single request is 1.24× faster at 10K and 1.48× at 200K (58 → 86 tok/s).
  Decode with the KV cache full is 1.23× to 1.51× faster. Single
  measurements, no variance
- **GLM-5, 744B-A40B, "preliminary"** (§4.5, Table 4): training-free only,
  long-context benchmarks only. Searched 1/4 gives Long Avg 78.0 against
  78.4, uniform 1/4 gives 72.7. The speedup ("at least 1.3×" beyond 100K)
  is stated in one sentence with no table. The Figure 1 comparison on the
  Artificial Analysis suite exists only as a plot

## Standing in the anthology

**Filed as the controlled measurement of index reuse, the half of
cross-layer sharing that keeps each layer's cache.** It extends [LIT-142](LIT-142.md):
the indexer, its KL objective, the two-stage warm-up and k = 2048 are
DSA's, and the change is to run that indexer in fewer layers. Six months
later DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](LIT-tmpqqtcd.md)) shipped the same reuse as its
*Reuse* layers, together with a shared KV cache this paper does not test.
So this paper is evidence for one part of [SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md) and for none of
its cache sharing. Read in full: [NOTE-tmpbzccl](../notes.d/NOTE-tmpbzccl.md).

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Negligible quality degradation" at
75% removal holds for the averages under the two conditions the abstract
names, greedy search or training. It does not hold for the obvious
implementation: uniform interleaving without training loses 7.2 Long Avg
points at 1/4 (Table 2). Averages hide single-benchmark losses, such as
GraphWalks 49.6 → 47.4 in the searched 1/4 pattern. The conclusion's
"without any performance degradation" is stronger than any table. Every
quality comparison is one run per arm, sampled at temperature 1.0, with no
error bars. The two DSA baselines, trained by different pipelines, differ
by 0.8 Long Avg points (50.2 and 51.0), the size of most of the gaps the
paper calls parity. The 744B result is training-free, long-context only
and called preliminary, and its speedup is not tabulated.

**What it does not say.** It does not compare reuse with a layer that
rescores a shared cache (V4.1's *Reindex*), it shares no KV, and the
training-aware result is a 5,000-step conversion on SFT data, not
pretraining. The 1/8 ratio was not tried with training.
