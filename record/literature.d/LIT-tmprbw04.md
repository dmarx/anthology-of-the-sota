---
status: Active
title: 'Reducing Transformer Key-Value Cache Size with Cross-Layer Attention'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-09'
published: '2024-05-21'
arxiv: '2405.12981'
first_author: 'Brandon'
keywords:
- 'cross-layer-attention'
- 'kv-cache'
- 'multi-query-attention'
- 'grouped-query-attention'
- 'cross-layer-kv-sharing'
- 'pareto-frontier'
extends:
- LIT-024
compared_against:
- LIT-100
summary: >-
  Brandon, Mishra et al. (2024), [ARXIV-2405.12981](https://arxiv.org/abs/2405.12981). Cross-Layer Attention:
  pairs of adjacent layers share one KV cache (CLA2), stacked on MQA. One run
  per configuration, Llama-like models trained from scratch on SlimPajama at
  2K context. With tuned learning rates, MQA-CLA2 halves the cache for +0.04
  validation perplexity at 1B/30B tokens (12.43 against 12.39) and +0.05
  Wikitext perplexity at 3B/100B (12.99 against 12.94). The cache sizes are
  computed, not measured in serving, and the paper says CLA does not reduce
  the KV read per decoding step.
---

# LIT-tmprbw04: Reducing Transformer Key-Value Cache Size with Cross-Layer Attention

Brandon, Mishra, Nrusimha, Panda and Ragan-Kelley (2024), MIT CSAIL and
MIT-IBM Watson AI Lab, [ARXIV-2405.12981](https://arxiv.org/abs/2405.12981), submitted 21 May 2024. William
Brandon and Mayank Mishra are equal first authors. Published at NeurIPS
2024. The record read arXiv v1, which is marked "Preprint. Under review".

## Key takeaways

- **The proposal** (§2.2): only some layers compute keys and values. The
  layers between them reuse the KV activations of an earlier layer, and
  only the producing layers are cached. CLA2 shares each KV projection
  between a pair of adjacent layers, CLA3 among three, and so on. It is
  orthogonal to MHA, GQA and MQA and stacks on any of them. Each layer keeps
  its own query projection
- **The setup** (§3.1, Table 2): Llama-like, pre-norm, SwiGLU, RoPE, AdamW,
  2048-token sequences, about 4M tokens per step. 1B models have 20 layers
  and see 30B tokens. 3B models have 32 layers and see 100B. Every
  configuration is trained once. Accuracy is validation perplexity on about
  4M held-out tokens, plus Wikitext and seven zero-shot benchmarks for the
  tuned models
- **The 1B design sweep** (Table 1, 20 models, all at one learning rate,
  3 × 10⁻⁴, which the authors call "conservative"): MQA-CLA2 at head
  dimensions 64, 90 and 128 beats plain MQA at the same cache size by 0.21
  to 0.48 perplexity (13.60 against 13.81 at 5,120 bytes per token). At
  head dimensions 256 and 512 the gain is 0.03. CLA3 and CLA4 beat plain
  MQA but lose to CLA2 at the same cache. Three non-uniform sharing
  patterns all lost to uniform pairs and cost slightly more cache
- **With tuned learning rates, 1B** (Table 3): H128-MQA-CLA2 12.43, against
  12.39 for H128-MQA (twice the cache) and 12.74 for H64-MQA (the same
  cache). Wikitext 19.29, 19.30 and 20.00. CLA2's best learning rate was
  2.25 × 10⁻³ against MQA's 1.5 × 10⁻³
- **3B, first set** (Table 5): CLA2 9.34 against 9.52 and 9.48. The
  authors expected CLA2 to tie the larger-cache baseline, not beat it. The
  same table has H64-MQA beating H128-MQA with half the cache, so the
  H128 baseline is the anomaly. Its tuned learning rate, 6.75 × 10⁻⁴, is
  below its 1B optimum
- **3B, second set** (Table 7, on a different cluster, software stack and
  data order, all at learning rate 10⁻³): H64-MQA-CLA2 12.99 Wikitext
  perplexity against 12.94 for H64-MQA and 13.34 for H32-MQA. Only Wikitext
  perplexity is reported for this set, no validation perplexity. H64-MQA's
  learning rate was carried over from the first set, not retuned
- **Downstream** (Tables 4, 6 and 8): no model "consistently wins or
  loses". At 1B CLA2 is 4.2 points below its larger-cache baseline on BoolQ
  and 1.6 on ARC-E. In the 3B second set it is 3.0 below on WinoGrande and
  4.4 above on BoolQ. Single runs, so these spreads are noise of unknown
  size
- **What CLA does not save** (§2.3): every layer still reads the shared
  cache from memory, so CLA "has no direct effect on the memory bandwidth
  consumed by the attention mechanism in each decoding step". The saving
  is capacity: batch size, sequence length, and persistent caches. No
  serving latency or throughput is measured; the paper leaves end-to-end
  inference evaluation to future work (§4)
- **Recommendation** (§4): use CLA2 on an existing MQA model, "a
  conservative change ... with relatively little risk", worth at most a
  1% perplexity change at head sizes 64 and 128

## Standing in the anthology

**Filed as the record's source for sharing the KV cache across layers in
a dense-attention model**, the axis DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](LIT-tmpqqtcd.md))
names third and builds CSA2 on. Read in full: [NOTE-tmp98sfp](../notes.d/NOTE-tmp98sfp.md).

It extends Shazeer's multi-query attention ([LIT-024](LIT-024.md)), and says so:
"take Multi-Query Attention a step further" by sharing KV heads between
layers as MQA shares them between query heads. Its recommended recipe is
CLA2 on top of MQA, and every tuned comparison in the paper is MQA with
and without CLA2. It also ran GQA ([LIT-100](LIT-100.md)) as a baseline. In the 1B
sweep GQA4 and GQA2 at head dimension 128 sit between MHA and MQA, and
adding CLA2 to GQA was less consistent than adding it to MQA (§3.2.1).

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Nearly the same accuracy as
unmodified MQA" holds in the tuned runs: +0.04 and +0.05 perplexity. The
larger Pareto margins (0.21 to 0.48) are against a *smaller-head* MQA
at the same cache, and come from the untuned sweep, where every model
sits about a full perplexity point above its tuned value (H128-MQA 13.54
untuned, 12.39 tuned). The 3B result that CLA2 "substantially" beats both
baselines comes from a baseline that lost to its own half-cache variant.

**The sentence that does the work is a systems one.** §2.3 says CLA
saves memory capacity and not memory bandwidth per decoding step, unlike
MQA and GQA. That decides where the technique pays: serving at large
batch or long context, or keeping caches resident. It is not a decode
speedup on its own.

**What the evidence does not reach.** Models up to 3B, contexts of 2K,
no long-context evaluation and no seed variance. In §3.2.1 the text says
GQA2-CLA2 was the only GQA variant to beat its same-cache baseline. Table 1
shows GQA4-CLA2 at 13.48 against GQA2's 13.52 and GQA2-CLA2 at 13.59
against MQA's 13.54, so the table reads the other way.
