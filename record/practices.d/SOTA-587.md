---
number: 587
status: Proposed
formerly:
- SOTA-tmprrccy
promote_when: >-
  A measured comparison on one model between bounded replay and an exact
  rebuild (or a persisted sliding-window cache), at the same prefix-cache
  hit positions, on tasks where the hit lands deep in a long multi-turn or
  agent session and the answer depends on what the window held: long-context
  retrieval and multi-turn agent benchmarks, with the difference reported
  as a number and against run-to-run variance. What would not satisfy it:
  a computed footprint or prefill saving, another deployment that adopts
  the scheme, or a report that the degradation was "negligible" in words.
consensus: unreplicated
consensus_note: >-
  One deployment from one lab, DeepSeek-V4.1-Flash (LIT-877). The paper
  says its experiments show the approximation barely affects quality and
  shows none of them, and its own conclusion names approximate
  sliding-window reconstruction as an uncharacterized robustness boundary.
  The receptive-field argument it rests on is cited to prior work not in
  the record. No second group has reported the scheme.
title: 'Do not persist sliding-window KV in the prefix cache; on a hit, rebuild it approximately by replaying only the last window of tokens'
version: 1
tags:
- inference-optimization
- attention-techniques
- systems-optimization
date: '2026-12-10'
source:
# LIT-877 states the scheme (§3.2), gives its footprint arithmetic and
# asserts, without numbers, that quality barely moves. It is the only
# evidence and the only statement.
- LIT-877
introduced_by:
# DeepSeek-V4's "Zero SWA Caching" recomputed missing sliding-window KV
# exactly; the bounded, approximate replay is V4.1's (LIT-877, §3.2.2).
- LIT-877
implementations:
- DeepSeek-V4.1-Flash (encoder and decoder bounded replay)
summary: >-
  DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §3.2. Sliding-window KV is reused only
  within minutes of a session, so keeping it in a persistent prefix cache
  for days wastes most of that cache. Drop it, keep only the global KV, and
  on a hit replay just the last window (128 tokens) instead of the layers ×
  window an exact rebuild needs. That takes the persistent cache to about
  1/8 of V4-Flash's, of which removing sliding-window KV is about half. The
  quality cost is asserted, not shown, and the authors list it as untested.
---
<!-- pattern-ok-file: retired-citations SOTA-473, SOTA-479 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-587: Do not persist sliding-window KV in the prefix cache; on a hit, rebuild it approximately by replaying only the last window of tokens

## What to do

In a model whose layers each carry a sliding-window attention (SWA) branch
beside a global attention path, and whose serving stack keeps a persistent
prefix cache for reuse across requests:

1. Keep only the global KV in the persistent cache (SSD or host memory).
   Hold SWA KV in a small short-lived pool instead: DeepSeek-V4.1-Flash
   uses 10% of each machine's host DRAM with a time-to-live of minutes,
   against at least 72 hours for global KV ([LIT-877](../literature.d/LIT-877.md), §3.2.1).
2. When a request hits the global KV but misses the SWA KV, replay only the
   last `n_win` tokens of the cached prefix, with SWA truncated to the replay
   segment, together with the uncached suffix. The replay regenerates SWA KV
   only and reuses the cached global KV unchanged.
3. Accept that the rebuilt state is approximate. An exact rebuild needs
   `L × n_win` tokens, because each layer's window depends on the window of
   the layer below.

[LIT-877](../literature.d/LIT-877.md) applies the same truncation a second time in its
encoder-decoder model: at every prefill the decoder's SWA KV is rebuilt from
the last `n_win` prompt tokens rather than from the `L/2 × n_win` an exact
decoder pass would need, so prefill can stop at the encoder. For that path
it also simulates the replay during post-training, "for added safety".

## Why

**The access patterns do not match.** [LIT-877](../literature.d/LIT-877.md) reports that in
DeepSeek-V4's deployment SWA KV was "nearly half" of the persistent cache,
while it is reused only "within a narrow, minute-scale window inside an
active session" and is dead once the session ends or the next turn begins.
Global KV has long-tail reuse; window KV does not. Holding both under one
long retention policy spends most of the window's storage on entries nobody
will read.

**An exact rebuild was too expensive to be the fallback.** V4 recomputed
missing SWA KV exactly, and [LIT-877](../literature.d/LIT-877.md) says that a full forward
pass over `L × n_win` tokens "proved prohibitive in production". Bounded
replay makes a miss cost `n_win` tokens, which is what makes it affordable
to evict the window cache at all. The paper calls it "the cornerstone of
the design".

**The footprint arithmetic.** V4.1's persistent cache is about 1/8 of
V4-Flash's under identical workloads, from two multiplicative factors: no
SWA KV (about half) and global KV at about 1/4 through layer sharing and
FP4 ([LIT-877](../literature.d/LIT-877.md), §3.2.1). Only the first factor is this practice. The
second is [SOTA-473](SOTA-473.md) and [SOTA-479](SOTA-479.md).

**The approximation is argued, not measured.** The case that replaying one
window suffices is that the effective receptive field of stacked SWA is
much smaller than `L × n_win`, cited to Chen et al. (2025), which is not in
the record. For quality, [LIT-877](../literature.d/LIT-877.md) says "our experimental evidence
confirms that this bounded replay strategy barely compromises response
quality" for the encoder path and that the decoder path has "only a
negligible impact". No table, figure or number is given for either.

## Conditions

- **Evidence is a sentence.** No measurement of the approximation is
  published. The paper's conclusion says "approximate state reconstruction
  in SWA Bounded Replay may still cause capability degradation in untested
  boundary cases" and names "SWA state reconstruction at cache-resumption
  boundaries" as what it will stress-test next
- **One architecture.** Every layer in V4.1 has a 128-token SWA branch,
  and all but the first two sit beside a compressed global path that
  carries long-range context. A model
  whose window layers are its only path for some of the network, or whose
  window is much longer than 128, is untested; a wider window makes the
  exact rebuild costlier and the receptive-field argument less certain
- **Results stop being position-independent.** Because the replayed state
  is approximate, the global and SWA KV computed for the uncached suffix
  depend on where the cache hit occurred. The same prompt can produce
  different states on a hit and on a miss
- **The decoder path was trained for.** V4.1 simulates decoder replay in
  post-training. Whether the encoder path, used only on cache misses, needs
  the same is not said
- **The saving assumes a workload.** That a short-lived pool "suffices to
  serve the vast majority of concurrent active sessions" is reported for
  DeepSeek's traffic, with no hit rate given

## Source

DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §3.2 and §6.

## Known implementations

- DeepSeek-V4.1-Flash: encoder replay on SWA misses, decoder replay at
  every prefill
