---
number: 543
status: Deferred
formerly:
- SOTA-tmpeycgq
promote_when: >-
  An RL run that trains with and without the compressibility gate on the
  same recipe and reports how often it fires, the rate of degenerate
  repetition in rollouts over training, response length, and final
  accuracy, with more than one seed; or a measurement of the gate's
  precision and recall against labelled degenerate rollouts at the chosen
  threshold. What would not satisfy it: another recipe that runs the gate
  and trains stably, which shows the gate was present and not that it did
  anything.
consensus: unassessed
consensus_note: >-
  One report uses it (LIT-867) and reports no measurement of it. Not
  assessed beyond that.
title: 'In RL, zero the reward of any rollout containing a chunk of token IDs that compresses below about 0.05 of its size under windowed zlib'
version: 1
tags:
- adaptation-and-tuning
- model-stability
- analysis-and-evaluation
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B), §IV-F (a, c): the gate's construction, its
# threshold and its rationale. Stated, not measured.
- LIT-867
introduced_by:
- LIT-867
implementations: []
summary: >-
  A verifier that reads only the final answer rewards a rollout that
  reaches it after a long stretch of degenerate repetition. ZAYA1-8B
  ([LIT-867](../literature.d/LIT-867.md)) compresses each rollout's token-ID bytes chunk by chunk with a
  stateful zlib whose window is 1 KB, and zeroes the task reward of any
  rollout with a chunk that compresses to under 5% of its size, whatever
  the verifier says. No flag rate, ablation or effect is reported.
---
<!-- pattern-ok-file: retired-citations SOTA-549 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-543: In RL, zero the reward of any rollout containing a chunk of token IDs that compresses below about 0.05 of its size under windowed zlib

## What to do

For each RL rollout, before computing advantages ([LIT-867](../literature.d/LIT-867.md), §IV-F(a)):

1. Serialize the rollout's token IDs to bytes and split them into
   fixed-size chunks, merging a short final chunk into the one before it.
2. Compress the chunks in order with one stateful zlib compressor: level-1
   deflate, a 2¹⁰ = 1024-byte LZ77 window (`wbits=-10`) and a
   `Z_SYNC_FLUSH` after each chunk, so each chunk's size reflects how well
   it compresses against the recent history.
3. For each chunk, compute r = (compressed bytes − flush overhead) / raw
   bytes.
4. If any chunk has r below 0.05, set the rollout's task reward to zero,
   regardless of the verifier's verdict.

Log the per-batch rate alongside reward and KL; ZAYA1-8B uses the same
statistic as its main canary for degenerate output.

## Why

The gate exists because a verifier that checks only the final answer
gives full reward to "a technically correct final answer at the end of a
long repetitive trace", and the policy then learns that repetition is
free. A chunk that compresses to a few percent of its size against the
last kilobyte is a span the model has already emitted, which is the
signature of degenerate looping or copying. Computing it per chunk rather
than over the whole response catches a degenerate span wherever it sits in
a long rollout, and a windowed compressor reacts to sequence-level
repetition, which the authors prefer to n-gram or token-frequency counts
because those are confounded by language and domain ([LIT-867](../literature.d/LIT-867.md), §IV-F(a)).

All of that is the paper's rationale. [LIT-867](../literature.d/LIT-867.md) reports no measurement of
the gate: not how often it fired, not what it caught, not an arm without
it. The threshold is described as "conservative".

## Conditions

- **Stated, not measured.** One recipe, ZAYA1-8B's, used it in
  production. The status is `Deferred` for that reason.
- **The chunk size is not given.** The paper writes "C tokens" and never
  states C, so the threshold cannot be reproduced exactly. The ratio also
  depends on how token IDs are serialized to bytes, which is not stated
  either.
- **It catches repetition, not gibberish.** Rare random tokens compress
  badly, the opposite end; the paper handles those separately ([SOTA-549](SOTA-549.md))
  and notes that both ends of the compressibility range could be filtered.
- **Zeroing is not a penalty.** A flagged correct rollout gets the reward
  of a wrong one; it is not pushed below. Whether a negative reward would
  work better is not discussed.
- **Legitimate repetition can trip it.** Long tables, repeated code or
  enumerations compress well against a 1 KB window. The authors call 0.05
  conservative; no false-positive rate is given.

## Source

Washbourne et al. (2026), [LIT-867](../literature.d/LIT-867.md) — ZAYA1-8B, §IV-F(a) and (c), Eq. 16.

## Known implementations

- ZAYA1-8B's RL stack ([LIT-867](../literature.d/LIT-867.md)).
