---
number: 527
status: Proposed
formerly:
- SOTA-tmpbk7fc
promote_when: >-
  A second group compares a model whose blocks are each run twice with
  shared weights against the unshared model of the same parameters AND
  against an unshared model of the same FLOPs (twice the depth), on a
  decoder at sub-billion scale, with more than one run per arm, and reports
  on-device decode latency for all three. To settle the variant, the same
  comparison of the immediate repeat against repeating the whole stack,
  with latency measured. What would not count: another accuracy gain at
  equal parameters alone, which is what LIT-876 already shows and which a
  model with twice the compute would be expected to buy.
consensus: unreplicated
consensus_note: >-
  One group, one paper, one run per arm. Layer sharing in general has a
  mixed record: Narang et al. (LIT-711) found ALBERT-style sharing worse at
  equal shape and fewer parameters, which is a different comparison from
  this one. Nobody else in the record measures sharing at equal parameters
  with compute doubled.
title: 'When weight memory binds on device and compute does not, run each transformer block twice in a row with shared weights'
version: 1
tags:
- tiny-models
- model-architecture
- inference-optimization
date: '2026-12-10'
source:
# LIT-876 (MobileLLM) holds the ablation at two sizes and two token budgets
# (Table 10), the comparison of sharing variants (Table 2) and the on-phone
# latency (Table 7).
- LIT-876
introduced_by:
# Cross-layer sharing is older (Universal Transformer, ALBERT, LIT-668); the
# immediate block-wise repeat is MobileLLM's proposal ("We propose immediate
# block-wise weight sharing").
- LIT-876
implementations:
- MobileLLM-LS
summary: >-
  Liu et al. (2024), [LIT-876](../literature.d/LIT-876.md). Running each block of a 30- or 32-layer
  sub-billion decoder twice in a row, at the same parameter count, raised an
  eight-task zero-shot average by 1.1 points at 125M and 350M on 0.25T
  tokens and by 0.7 and 0.8 on 1T. On an iPhone 13 the shared 2 × 30 model
  ran 2.6% slower than the 30-layer one, where an unshared 60-layer model
  ran 86% slower. Compute per token doubles, and no arm compares the shared
  model with an unshared one of equal FLOPs. Repeating the whole stack in
  order scored higher than the immediate repeat; the immediate one was
  chosen for cache locality, which is argued, not measured.
---
<!-- pattern-ok-file: retired-citations SOTA-403, SOTA-411, SOTA-419 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-527: When weight memory binds on device and compute does not, run each transformer block twice in a row with shared weights

## What to do

When a small decoder has to fit a weight budget (a phone's memory, a
download size) and decoding on the target is limited by moving weights
rather than by arithmetic:

1. Fix the parameter budget and the shape of the unshared model as usual.
2. Execute each transformer block twice in succession, with the same
   weights, before moving to the next block. A 30-layer model then runs 60
   layers deep with 30 layers of weights.
3. Count the model's size by the distinct weights, and its cost by the
   doubled depth.

## Why

**At equal parameters it gained about a point at both sizes and both
budgets.** MobileLLM ([LIT-876](../literature.d/LIT-876.md), Table 10) adds the repeat as the last step of
its design roadmap, to a 30-layer, d = 576, 124.6M model and a 32-layer,
d = 960, 345.3M model, scoring an average of eight zero-shot commonsense
tasks:

| | 125M, 0.25T | 125M, 1T | 350M, 0.25T | 350M, 1T |
|---|---|---|---|---|
| unshared | 45.0 | 46.3 | 49.9 | 51.3 |
| each block twice | 46.1 | 47.0 | 51.0 | 52.1 |

One run per arm, no seeds. The gain shrinks with four times the tokens but
does not vanish, and the 1T gain is about what 0.25T → 1T bought the
unshared model at 125M (1.3).

**On a phone the repeat is nearly free in time; a deeper model is not.**
Table 7 of [LIT-876](../literature.d/LIT-876.md) measures the 125M models on an iPhone 13 with ExecuTorch
on Metal, FP16, averaged over 50 iterations: execution 15.6 ms for 30
unshared layers, 16.0 ms for the shared 2 × 30, and 29.0 ms for an unshared
60-layer model; loading and initialization rise 2.2% for the shared model
and 143% for the 60-layer one. Twice the arithmetic for 2.6% more time is
what a weight-movement-bound decoder looks like, and it is the regime the
title names. What one iteration covers (tokens, sequence length) is not
stated.

**The immediate repeat is chosen for locality, not accuracy.** The authors
compare three ways of sharing on shallower 8-layer and 15-layer models
(Table 2): no sharing 44.6 / 49.6, immediate block-wise 45.0 / 50.2, the
whole stack run twice in order ("repeat-all-over") 45.2 / 50.7, and the
stack run forward then backward 44.8 / 50.1. They choose the immediate
repeat because a single block fits a phone's roughly 20 MB of SRAM, so the
second pass reads weights already on chip. That argument is not measured
against repeat-all-over on a device.

## Conditions

**Compute doubles, and the equal-FLOP comparison was not run.** The gain is
at equal parameters. A model with twice the depth and twice the compute is
expected to do better; Table 7 has an unshared 60-layer model for latency but
reports no accuracy for it. So the result says the repeat buys accuracy
cheaply where time is set by weight movement. It does not say sharing beats
spending the same compute some other way, and where compute binds (a
server at large batch, training cost) the trade is the opposite one, as
[SOTA-419](SOTA-419.md) states for a fixed compute budget.

**Repeat count is not settled.** The appendix says three or four repeats
"diminish" the gain, but its Table 14 has four repeats best at both sizes
(45.3 and 50.4, against 45.0 and 50.2 for two; three gives 45.0 and 49.4).
One run each, on the shallow ablation models. Two is the tested choice, not
a demonstrated optimum.

**Scale and evidence.** 125M and 350M decoders, one group, one run per arm,
an eight-task average whose neighbouring rows in the paper's own tables
move by about 0.5. The sharing-strategy and repeat-count ablations were on
8- and 15-layer models, not the deep ones shipped.

**Not the neighbours' claims.** [SOTA-403](SOTA-403.md) says, from ALBERT, to share
attention parameters across layers and not feed-forward ones, at equal shape
with fewer parameters; this shares whole blocks and uses the sharing to
double depth at equal parameters, so the two do not conflict. [SOTA-411](SOTA-411.md) trains a
recurrent core on a sampled iteration count so that inference can choose
its depth; here the repeat count is fixed at training and inference.

## Source

Liu et al. (2024), [LIT-876](../literature.d/LIT-876.md) — §2.3, Tables 2, 7, 10 and 14.

## Known implementations

- MobileLLM-LS (code released; whether the -LS checkpoints were released was not checked)
