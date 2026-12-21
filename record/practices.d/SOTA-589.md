---
number: 589
status: Proposed
formerly:
- SOTA-tmps4rkt
promote_when: >-
  The diagnostic applied to an MoE known to have collapsed (trained with
  balancing switched off, or with a router that sends most tokens to few
  experts) and to a healthy MoE of the same design, showing that it
  separates them by more than the spread among healthy models, ideally
  tracked over training as collapse sets in. What would not count: more
  readings of healthy public MoEs, which widen the reference range without
  showing that the measure detects anything.
consensus: unreplicated
consensus_note: >-
  One group's measurement on four public MoEs, its own among them. The
  authors present it as a sanity check, "not an evaluation benchmark", and
  no other paper in the record uses it.
title: 'Check a trained MoE for expert redundancy by the within-layer overlap of its experts'' weight subspaces, read against the random baseline and against other public MoEs'
version: 1
tags:
- analysis-and-evaluation
- model-architecture
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B) defines the diagnostic (Appendix D, Eqs. 30–31) and
# reports it for four public MoEs (Table XV), which gives the reference range.
- LIT-867
introduced_by:
- LIT-867
implementations: []
summary: >-
  Zyphra (2026), [LIT-867](../literature.d/LIT-867.md), Appendix D. For each pair of experts in a layer,
  take the top-128 singular subspace of each expert's first FFN projection
  (or of its output projection), compute the normalized squared Frobenius
  norm of their product, and average over pairs and layers. Independent
  random subspaces give d/D, 0.0625 at D = 2048. Four public MoEs, ZAYA1-8B,
  Qwen3-30B-A3B, OLMoE-1B-7B and LFM2-8B-A1B, sit at 1.45×, 1.48×, 1.65× and
  2.12× that baseline on the input side and 1.36× to 1.88× on the output
  side. It needs only the weights. It has not been shown to detect a
  collapsed model.
---
<!-- pattern-ok-file: retired-citations SOTA-148 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-589: Check a trained MoE for expert redundancy by the within-layer overlap of its experts' weight subspaces, read against the random baseline and against other public MoEs

## What to do

To check whether a trained mixture-of-experts model's experts have become
copies of each other, measure how much their weight subspaces overlap,
using only the checkpoint ([LIT-867](../literature.d/LIT-867.md), Appendix D):

1. For each MoE layer l and expert e, take the expert's projection weights:
   for the input side, the first FFN projection (gate and up concatenated
   along the FFN dimension for a gated FFN); for the output side, the down
   projection.
2. Compute the top-d singular subspace Q_{l,e} (right singular vectors for
   the input side, left for the output side), with d = 128.
3. For each pair of experts i, j in the same layer, compute
   s = ‖Q_iᵀ Q_j‖²_F / d.
4. Average over all off-diagonal pairs and all MoE layers. Report the raw
   value, the ratio ρ = s / (d/D) to the random-subspace baseline, and the
   spread over pairs.
5. Read the ratio against other MoEs measured the same way, not against 1:
   healthy models sit well above the random baseline.

## Why

**It needs nothing but the weights, and it has an analytic floor.** For
independent random d-dimensional subspaces of R^D, the expected overlap is
d/D, so the ratio has a fixed zero point. [LIT-867](../literature.d/LIT-867.md) reports, at d = 128 and
D = 2048 (baseline 0.0625), Table XV:

| model | experts/layer | input overlap | ρ | output overlap | ρ |
|---|---|---|---|---|---|
| ZAYA1-8B | 16 | 0.0904 ± 0.0244 | 1.45× | 0.0990 ± 0.0289 | 1.58× |
| LFM2-8B-A1B | 32 | 0.1328 ± 0.0502 | 2.12× | 0.1174 ± 0.0441 | 1.88× |
| OLMoE-1B-7B | 64 | 0.1031 ± 0.0397 | 1.65× | 0.0872 ± 0.0256 | 1.40× |
| Qwen3-30B-A3B | 128 | 0.0923 ± 0.0333 | 1.48× | 0.0851 ± 0.0226 | 1.36× |

The ± is the standard deviation over expert pairs. So a released, working
MoE reads about 1.4× to 2.1× the random floor, and a reading inside that
range is evidence against obvious collapse in the sense the authors use it.
ZAYA1-8B's input overlap also rises with depth, from 0.075 in the first
quarter of its layers to 0.105 in the last (Figure 13, as the text gives
it).

**Why one would want it.** ZAYA1-8B routes each token to one expert with no
shared expert, the configuration in which [SOTA-149](SOTA-149.md)'s argument says experts
should be forced to duplicate common knowledge. The authors use this
diagnostic to say their experts did not collapse into copies. That is the
use it supports: a cheap check after training, on any checkpoint.

## Conditions

**It has not been shown to detect collapse.** All four models measured are
released, working MoEs. No collapsed model, and no model tracked over
training, is reported. So the range above is a reference for what healthy
looks like, and the threshold at which a reading means trouble is unknown.
That is why this is `Proposed`, and what `promote_when` asks for.

**It does not test a shared expert.** The four models differ in expert
count, routing and, the paper does not say which, whether they keep a
shared expert. ZAYA1-8B's reading is close to Qwen3-30B-A3B's, which does
not settle whether dropping a shared expert costs anything. The authors
scope their own reading to "evidence against obvious expert collapse, not
... a claim that ZAYA1-8B has stronger output-side specialization".

**It reads directions, not function.** Two experts can share input
directions and still compute different functions, and two experts with
disjoint subspaces can be idle. The diagnostic is complementary to measuring
routing load ([SOTA-148](SOTA-148.md)'s concern) and to ablating experts, and replaces
neither. The comparison is also sensitive to d and D, so readings are
comparable only at the same d and the same comparison dimension.

**One measurement each, by the authors of one of the four models.**

## Source

Zyphra (2026), [LIT-867](../literature.d/LIT-867.md) — Appendix D, Eqs. 30–31, Table XV.

## Known implementations

-
