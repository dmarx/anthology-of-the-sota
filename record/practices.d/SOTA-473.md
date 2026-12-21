---
number: 473
status: Proposed
formerly:
- SOTA-tmpih9oi
promote_when: >-
  A comparison at matched parameters, data and training tokens: the same
  sparse-attention model with a compressed cache per layer, against caches
  shared across groups of layers, with and without per-layer re-selection.
  It must report long-context retrieval at the deployed length (RULER or
  MRCR at 128K and above), not only short-context benchmarks, and the
  difference must exceed run-to-run variance. A model report that ships
  sharing and compares itself with an earlier generation does not count,
  and neither does a computed cache size.
title: 'Share the global KV cache across groups of layers in a sparse-attention model, and let some sharing layers re-select their own top-k'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-09'
source:
- LIT-877
introduced_by:
# The combination (share the cache across layers, but decouple that from
# sharing the top-k selection) is this paper's, and it says so in §2.3. Its
# parts are older. Cross-Layer Attention (LIT-880) for sharing KV
# between adjacent layers is in the record, as SOTA-462. YOCO (LIT-873)
# for projecting the upper half's KV from the lower half is SOTA-467, and
# IndexCache (LIT-866) for reusing top-k indices across layers is
# SOTA-463.
- LIT-877
extends:
- SOTA-462
- SOTA-463
consensus: unreplicated
consensus_note: >-
  One model from one lab, DeepSeek-V4.1-Flash (LIT-877). The
  ingredients have earlier proposals. Cross-Layer Attention (LIT-880)
  and IndexCache (LIT-866) are in the record, each testing one
  ingredient: CLA shares the cache between pairs, IndexCache shares the
  selection with per-layer caches. YOIO and HySparse are not. Gemma 4
  E2B and E4B (LIT-864) ship plain cross-layer sharing in dense
  attention, also without ablation. No other report in the record ships
  the sparse-attention form.
  Its predecessor DeepSeek-V4 (LIT-139) keeps a cache per attention
  layer.
implementations:
- DeepSeek-V4.1-Flash
summary: >-
  DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md). V4.1-Flash's 38 sparse-attention layers
  read 4 caches. One layer per group computes the compressed KV and indexer
  keys. Reindex layers rescore those keys with their own indexer query for a
  fresh top-512. Reuse layers take the selection as well. With an FP4 cache,
  that is 890 bytes per token, a quarter of V4-Flash. The paper states the
  design and does not ablate it. Its own conclusion lists CSA2 selection
  errors as an uncharacterized failure boundary.
---

<!-- pattern-ok-file: retired-citations SOTA-463, SOTA-555 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-467 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-462 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-479 — Proposed, the precision half of the same KV budget, filed from the same paper -->

# SOTA-473: Share the global KV cache across groups of layers in a sparse-attention model, and let some sharing layers re-select their own top-k

## Source

DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md) — DeepSeek-V4.1-Flash, §2.3, §4.2.1,
§3.1.2.

## The practice

A KV cache can be made smaller along three independent axes, and
[LIT-877](../literature.d/LIT-877.md)'s §2.3 names them. The first is the size of each entry:
grouped-query attention keeps fewer key-value heads, and a shared latent
([SOTA-147](SOTA-147.md)) keeps one small vector for all heads. The second is the
sequence: pool every m tokens into one entry, as DeepSeek-V4 ([LIT-139](../literature.d/LIT-139.md)) did
at 4:1 and 128:1. The third is depth: let a layer read a cache another
layer computed. This practice is the third.

**Group the global-attention layers, and compute the cache once per group.**
In the first layer of each group (*Full*), compute the compressed main KV
and the indexer keys, run the indexer, and attend over the top-k. Every
other layer in the group reads that cache. Each layer keeps its own query
and its own local sliding-window KV, so layers still differ in what they
ask and in what is nearby.

**Decouple sharing the cache from sharing the selection.** A *Reuse* layer
also takes the previous layer's top-k indices and runs no indexer. A
*Reindex* layer keeps the shared cache but scores it with its own indexer
query and picks its own top-k. The bet is that layers need to *read
different parts* of the context more than they need *different caches* of
it.

[LIT-877](../literature.d/LIT-877.md) introduced this combination and ships it in V4.1-Flash. The
encoder's 18 sparse layers form three groups of six (Full plus five Reuse)
at 2:1 sequence compression. The 20 decoder layers share one uncompressed
cache: Full plus three Reuse, then four groups of Reindex plus three Reuse.
38 layers read 4 caches. With the cache in FP4 ([SOTA-479](SOTA-479.md)), the global
KV is 890 bytes per token, which the paper puts at a quarter of
V4-Flash's. The record's arithmetic reproduces the 890 from that
configuration. Note what that layout gives back: V4.1 compresses the
sequence *less* than V4 did (2:1 and 1:1, against 4:1 and 128:1). The
layer axis paid for that and for the rest of the saving.

## What was measured

**Nothing in isolation.** [LIT-877](../literature.d/LIT-877.md) compares V4.1-Flash only with
V4-Flash and V4-Pro. Those were trained on 32–33T text tokens against
V4.1's 45T multimodal, at different sizes, with a different post-training
pipeline. Sharing arrived together with a dozen other changes. The
long-context base benchmark is the one that could have shown a cost, and
it barely moves: LongBench-V2 is 45.2 against V4-Flash-Base's 44.7, and
V4-Pro-Base scores 51.5. That is weak evidence that sharing did not break
long context. It says nothing about what a model with per-layer caches
would have scored on the same data.

**The authors name the risk.** The conclusion lists "potential selection
errors in CSA2" among the "robustness boundaries that have yet to be fully
characterized", with sparse retrieval over long contexts as the area to
stress-test.

## Conditions

- **A sparse-attention model with a learned indexer** ([SOTA-138](SOTA-138.md)). Reindex
  needs an indexer to rescore with. In a dense-attention model this reduces
  to plain cross-layer KV sharing, which [LIT-877](../literature.d/LIT-877.md) does not test.
  Cross-Layer Attention ([LIT-880](../literature.d/LIT-880.md)) does, at 1–3B and 2K context:
  sharing between pairs of layers costs about 0.04 perplexity at a tuned
  learning rate, and groups of three or four were already worse than
  pairs at equal cache. That is [SOTA-462](SOTA-462.md), which this practice extends
  to groups of six and twenty, and [SOTA-463](SOTA-463.md), whose selection reuse
  it adds the shared cache to. The one measurement in the record of a
  cache shared that widely is YOCO's ([LIT-873](../literature.d/LIT-873.md), [SOTA-467](SOTA-467.md)): one
  projected cache for the upper half, with the lower half's attention
  changed at the same time, so it does not isolate the sharing
- **The local window stays per layer.** Every layer keeps its own 128-token
  sliding-window KV computed from its own hidden state. Sharing the global
  cache without that branch is a different design
- **Training needs plumbing.** A layer and the cache it reads may sit on
  different pipeline stages. §3.1.2 describes shadow indexer replicas, extra
  pipeline payloads and micro-batch lifetime tracking to support it
- **Combined in the paper with a Causal Encoder-Decoder.** The decoder's one
  cache is projected from the encoder's final hidden state, after YOCO
  ([LIT-873](../literature.d/LIT-873.md), [SOTA-467](SOTA-467.md)).
  This saves prefill compute rather than cache size, and is a separate
  choice that [LIT-877](../literature.d/LIT-877.md) does not separate either

## What this does not say

**It does not say how many layers can share.** Groups of six in the
encoder and twenty in the decoder are one configuration. No sweep is
reported.

**It does not say Reindex is better than Reuse.** The paper argues that
fresh selection keeps layers flexible. No comparison is shown.

**It does not retire sequence compression or a shared latent.** It stacks
with both. The paper's point is that the three axes multiply.

**It does not bound what a Reindex layer searches.** In V4.1's decoder
the Reindex layers score only a candidate pool built by the first
indexer, a separate mechanism filed as [SOTA-555](SOTA-555.md).

## Known implementations

- DeepSeek-V4.1-Flash (CSA2)
