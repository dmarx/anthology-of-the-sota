---
number: 591
status: Proposed
formerly:
- SOTA-tmps97y0
promote_when: >-
  A group other than DeepSeek extends several pre-training checkpoints of
  one model through the same long-context recipe, with more than one seed
  per extension, and shows long-context scores tracking the starting loss;
  and a pair of architectures whose ranking after extension differs between
  the matched-step and the matched-loss comparison. The second is what
  would show the control changes conclusions. What would not count: another
  paper that reports a matched-loss arm and reaches the same verdict as its
  matched-step arm, which is all the present evidence shows.
consensus: unreplicated
consensus_note: >-
  Argued once, from one model's three checkpoints, and applied once, in
  the paper that argues it (LIT-869, §5). No second group in the record
  compares long-context extensions at matched pre-training loss.
title: 'When comparing architectures after a long-context extension, also start them from checkpoints matched on pre-training loss, not only on steps'
version: 1
tags:
- analysis-and-evaluation
- adaptation-and-tuning
- model-architecture
date: '2026-12-10'
source:
# LIT-869 (Engram), §5.2 and Table 2: three Engram-27B checkpoints through
# one 32k YaRN extension, and the iso-loss comparison with MoE-27B.
- LIT-869
introduced_by:
- LIT-869
implementations: []
summary: >-
  Cheng, Tian et al. (2026), [LIT-869](../literature.d/LIT-869.md). Extending Engram-27B's checkpoints at
  41k, 46k and 50k pre-training steps through the same 32k YaRN stage, long
  perplexity fell with every later checkpoint, so a model that reaches lower
  loss sooner will look better at long context at matched steps for that
  reason alone. Compare it also at the checkpoint whose pre-training loss
  matches the baseline's. In the paper the two comparisons agreed: Engram
  led at both. One model, single runs.
---
<!-- pattern-ok-file: retired-citations SOTA-468 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-591: When comparing architectures after a long-context extension, also start them from checkpoints matched on pre-training loss, not only on steps

## What to do

When the claim is that an architecture is better at long context, and the
evidence is a context-extension stage run on two pre-trained models, do
not stop at the final checkpoints of equal-length pre-training runs.
Extend, under the identical recipe, an earlier checkpoint of the
lower-loss model whose pre-training loss equals the baseline's final
loss, and report both comparisons. A lead that survives at matched loss
is about the architecture. A lead that exists only at matched steps may
be the better base model showing through.

## Why

**Long-context scores moved with the starting checkpoint, inside one
architecture.** [LIT-869](../literature.d/LIT-869.md) (§5, Table 2) put Engram-27B checkpoints from
41k, 46k and 50k steps (pre-training loss 1.66, 1.63, 1.62) and the final
MoE-27B (50k steps, 1.63) through the same extension: YaRN, 32,768-token
context, 5,000 steps, 30B tokens. Across the three Engram checkpoints,
LongPPL fell on all four sets (books 4.37, 4.19, 4.14; long chain of thought
14.26, 13.59, 13.41) and RULER multi-query NIAH rose 89.5, 97.0, 97.0 and
variable tracking 83.2, 87.2, 89.0. The paper concludes that long-context
performance "is intrinsically coupled with the general modeling ability of
the base model", so an architectural comparison "must control for this
confounding variable by aligning base model loss, rather than merely
aligning training steps".

**Not every score followed.** Single-needle NIAH went 99.6, 97.6, 99.3,
frequent-word extraction 99.6, 98.6, 99.3 and RULER QA 44.0, 37.5, 40.5. The
paper's "improves monotonically" holds for perplexity and for four of the
eight RULER categories. One extension per checkpoint, no seeds, so these
reversals cannot be told from noise, and nor can the trend's smaller steps.

**In the paper, the control did not change the verdict.** At matched loss
(Engram at 46k against MoE at 50k, both 1.63 to two decimals), Engram was
ahead on all four LongPPL sets and on multi-query NIAH (97.0 against 84.2)
and variable tracking (87.2 against 77.0), and behind on single-needle NIAH
(97.6 against 100.0) and common-word extraction (4.3 against 4.5). At
matched steps it was ahead on the same tasks and still behind on
single-needle (99.3). So the paper shows the control is cheap — a
checkpoint already saved and one more extension run — and shows the
confound exists within a model. It does not show a case where the
matched-step comparison would have misled.

## Conditions

- **One model, one recipe, single runs.** The coupling between starting
  loss and long-context score is three checkpoints of Engram-27B. Whether
  it holds for the baseline architecture, or for other extension recipes,
  is untested.
- **Matching loss needs comparable losses.** The two models share
  tokenizer, data and order, so their losses are on one scale. Across
  tokenizers they are not ([SOTA-468](SOTA-468.md)), and a matched-loss checkpoint is then
  undefined.
- **Two decimals is a coarse match.** Table 2 prints losses to two places.
  How close the 46k checkpoint's loss is to MoE-27B's is not given.
- **It controls for base quality, not for training compute.** The
  matched-loss arm gives the better architecture less pre-training, which
  is the point. It is not a compute-matched comparison, and the paper also
  reports that one (the matched-step arm).

## Source

Cheng, Tian et al. (2026), [LIT-869](../literature.d/LIT-869.md) — §5.1, §5.2, Table 2.

## Known implementations

-
