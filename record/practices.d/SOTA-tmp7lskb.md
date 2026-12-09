---
status: Proposed
promote_when: >-
  A comparison that isolates the shared cache: the same constant-memory
  lower half under two upper halves, one with a cache per layer and one
  cross-attending to a single cache projected from the middle, at matched
  parameters, data and tokens. It must report long-context retrieval at
  the trained length and more than one seed. A comparison against a full
  Transformer does not count, because it changes the lower half too.
title: 'Compute the global KV cache once, from the middle of the network, and let the upper half cross-attend to it; stop prefill there'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-09'
source:
- LIT-tmplw6hm
introduced_by:
- LIT-tmplw6hm
consensus: unreplicated
consensus_note: >-
  One paper, single runs, quality shown only against a full Transformer
  (LIT-tmplw6hm). DeepSeek-V4.1-Flash's Causal Encoder-Decoder
  (LIT-tmpqqtcd) is built after it, with no ablation of its own; that is
  adoption (DP-005).
implementations:
- YOCO-3B-1M
- DeepSeek-V4.1-Flash (Causal Encoder-Decoder)
summary: >-
  Sun et al. (2024), [LIT-tmplw6hm](../literature.d/LIT-tmplw6hm.md). You Only Cache Once: the lower half of
  the layers uses constant-memory attention (sliding window or gated
  retention) and ends in one projected KV cache, which every upper layer
  cross-attends to. The global cache is one layer's worth, and prefill can
  stop at the middle. At 3B and 1M tokens, inference memory measured 9.38×
  lower than a GQA Transformer. Loss was comparable to a Transformer from
  160M to 13B at 10B tokens, single runs, with the lower half changed at
  the same time.
---

<!-- inactive-ok-file: SOTA-tmp0qhqj — Proposed, named as a practice this document bears on or sits beside -->
<!-- inactive-ok-file: SOTA-tmpih9oi — Proposed, named as a practice this document bears on or sits beside -->
<!-- inactive-ok-file: SOTA-tmpocplo — Proposed, named as a practice this document bears on or sits beside -->
# SOTA-tmp7lskb: Compute the global KV cache once, from the middle of the network, and let the upper half cross-attend to it; stop prefill there

## Source

Sun et al. (2024), [LIT-tmplw6hm](../literature.d/LIT-tmplw6hm.md) — You Only Cache Once: Decoder-Decoder
Architectures for Language Models. Read as [NOTE-tmpayf4v](../notes.d/NOTE-tmpayf4v.md).

## The practice

**Split the stack in two.** The lower half, the *self-decoder*, mixes
tokens with something whose memory does not grow with the context: a
sliding window, or gated retention, a linear recurrence. Its output is
projected once into a key and value for every token. That is the only
global cache.

**The upper half only reads it.** Each upper layer, the
*cross-decoder*, has no self-attention: it cross-attends, causally, to the
shared cache and then runs its MLP. Every upper layer keeps its own query,
so layers still ask different questions of the same memory.

**Prefill can stop at the middle.** The cache depends only on the lower
half, so a prompt can be cached without running the upper layers on it.
Only the tokens being generated go through the whole network.

This is the depth axis taken to its end. [SOTA-tmp0qhqj](SOTA-tmp0qhqj.md) shares a cache
between pairs of adjacent layers, and [SOTA-tmpih9oi](SOTA-tmpih9oi.md) across groups of six
to twenty in sparse attention. Here one cache serves half the network.
It is a different design from both, not a wider group: the cache is a
dedicated projection rather than any layer's own, and the layers below it
hold no global cache at all.

## What was measured

- **Loss, against a full Transformer, single runs.** From 160M to 13B at
  10B tokens and 2K context, YOCO's loss was comparable to a Transformer's
  (a plot only). At 160M (Table 8): YOCO with gated retention 3.530, YOCO
  with a sliding window 3.553, Transformer 3.564. The sliding-window
  variant's window was 1,024, half the training length.
- **Memory and speed, measured, at 3B on H100s.** Inference memory was
  about 2× lower at 32K and 9.38× lower at 1M (12.4 GB). Throughput was
  9.6× higher at 512K, partly from a larger batch. The 80× cache-per-token
  figure is computed and equals the layer count.
- **Retrieval at 128K after extension to 1M.** Multi-needle recall 0.98,
  0.98, 0.84 and 0.56 at 1, 2, 4 and 8 needles, against MiniCPM-128K's
  1.00, 1.00, 0.54 and 0.56.

## Conditions

- **Nothing isolates the shared cache.** Every comparison is against a
  full Transformer, so the lower half's attention changes along with the
  sharing. The split point is never varied
- **The prefill figures carry the lower half's speed with them.** The
  measured prefill gain is for gated retention below. The "at least half"
  saving from stopping at the middle is argued from the layer count. The
  1M Transformer point would need about 116 GB on an 80 GB GPU, and the
  paper does not say how it was obtained
- **The sliding-window form is the less tested one.** YOCO-SWA is absent
  from the longer-context and profiling experiments. That matters for
  [SOTA-tmpocplo](SOTA-tmpocplo.md), which it would otherwise extend by sharing one cache
  across all global layers
- **The quality comparisons are at 2K and 10B tokens.** The one
  long-context result is retrieval at 128K, with no matched baseline

## What this does not say

**It does not say a single cache costs nothing.** The evidence is that a
whole changed architecture matched a Transformer at short context.

**It does not say CLA-style groups can be widened to half the network.**
[SOTA-tmp0qhqj](SOTA-tmp0qhqj.md) found groups of three and four worse than pairs. YOCO's
cache is a projection learned for the purpose, which is why that result
does not transfer either way.

## Known implementations

- YOCO-3B-1M ([LIT-tmplw6hm](../literature.d/LIT-tmplw6hm.md)), with gated retention below
- DeepSeek-V4.1-Flash's Causal Encoder-Decoder ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)), whose
  decoder's single cache is projected from the encoder's final hidden
  state, "inspired by YOCO"; see [SOTA-tmpih9oi](SOTA-tmpih9oi.md)
