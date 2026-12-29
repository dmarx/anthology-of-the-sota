---
number: 317
status: Active
formerly:
- SOTA-tmp6xtka
promote_when: >-
  The same dissociation shown under a compression method rather than under
  deletion: smallest-decile directions represented at reduced precision
  instead of zeroed, with the damage curve against bit-width reported beside
  the curve against deletion. That would separate "these directions carry
  information" from "these directions cannot be removed", which are different
  instructions for anyone choosing a format. What would NOT meet it: another
  paper reporting that pruning small singular values hurts, or helps. Both
  are already held, and the order of operations that reconciles them is what
  this practice is about.
consensus: unreplicated
consensus_note: >-
  One group, and an unusually well-controlled one: the dissociation is shown
  by three instruments that agree — random-matrix departure, overlap with the
  activation covariance, and benchmark damage — and it reconciles two
  previously conflicting published results by varying only the order of
  pruning and fine-tuning. A second group has since reached the same
  instruction at a matrix LIT-517 did not test: LIT-926 truncated the
  unembedding of ten pretrained models up to 8B without retraining, and
  dropping directions by singular value cost 0.11–1.24 nats more than
  random truncation of equal rank. That does not cover the fine-tuning-order
  claim or reduced precision. A third group reached the same instruction
  with a different instrument: LIT-907 projected LLaMA-2 13B's
  residual stream onto bands of the unembedding spectrum, and a filter that
  suppressed 25% of the singular vectors while keeping the head and the
  bottom 5% band moved NLL only from 2.47 to 2.74 after layer 12, where
  filters that drop the bottom band fail, because that band carries the
  attention sink on the beginning-of-sequence state. That is activation
  projection, not weight pruning, and covers neither the fine-tuning-order
  claim nor reduced precision. The
  neighbouring measurement in LIT-516 is independent evidence that
  matrices differ, not evidence about this particular claim.
title: 'Do not rank singular directions by magnitude when deciding what to discard; check the small end, and check it after fine-tuning'
short_label: "Test low singular values"
version: 1
tags:
- inference-optimization
- analysis-and-evaluation
date: '2026-09-22'
source:
- LIT-517
introduced_by:
- LIT-517
implementations: []
summary: >-
  Staats, Thamm and Rosenow (2024), [LIT-517](../literature.d/LIT-517.md) — in a
  transformer's **non-square** matrices, the smallest singular directions
  carry data directions and their removal is catastrophic: Llama-3 8B on
  GSM8K falls from 43.2% to **2.0%** when the smallest decile of the
  Down-Projection goes, against 40.0% for the same decile of the square
  Attention-Output. And the damage only appears if you prune *after*
  fine-tuning.
---

# SOTA-317: Do not rank singular directions by magnitude when deciding what to discard; check the small end, and check it after fine-tuning

## Source

Staats, Thamm and Rosenow (2024), [LIT-517](../literature.d/LIT-517.md) — read as
[NOTE-263](../notes.d/NOTE-263.md).

## When this applies

Whenever you drop or degrade singular directions and choose them by
magnitude: SVD pruning, truncated low-rank approximation, deciding which part
of a decomposition gets the cheap number format. The default assumption it
argues against is Eckart-Young's — that the smallest singular values are the
right ones to lose because losing them changes `‖W′ − W‖₂` least. That is
true about the norm and it is not an argument about the function.

## Do this

**Separate square from non-square matrices before you generalize.** For a
rectangular matrix the Marchenko-Pastur support has a lower edge strictly
above zero, so singular values can sit *below* the bulk as well as above it.
Square matrices cannot produce that, and the two behave differently.

**Measure damage per decile rather than assuming monotonicity.** Zero one
decile of one matrix type across all blocks and evaluate. For square matrices
the damage decreases monotonically from large to small. For non-square ones it
does not. The recommendation originates in [LIT-517](../literature.d/LIT-517.md), which used the
Marchenko-Pastur law as a null for trained weights, found the small singular
directions of non-square matrices overlapping the activation covariance far
outside a 3σ random band, and then zeroed deciles to see what losing them
costs:

| Llama-3 8B, GSM8K 3-shot, 43.2% baseline | smallest decile removed |
|---|---|
| Down-Projection (non-square) | **2.0%** |
| Gate-Projection (non-square) | 34.1% |
| Attention-Output (square) | 40.0% |
| Query (square) | 40.3% |

On RULER at 8192 context, removing the smallest decile from all layers scores
**0.0** on all five tasks — indistinguishable from removing the largest.

**Test in the order you will deploy in.** Prune-then-fine-tune and
fine-tune-then-prune give opposite answers on the same model and the same
decile. On BERT across BoolQ, RTE and SST2, pruning first lets fine-tuning
recover the loss; fine-tuning first and then pruning degrades all three
significantly against a 3σ band from six unpruned runs. So a pruning result
measured on a base model does not transfer to an aligned or fine-tuned one.

## What this explains that was previously a contradiction

Two published results disagreed: one found small singular values essential,
another found removing them *improved* reasoning — GPT-J on CounterFact
13.3% → 24.1% off a single layer, [LIT-518](../literature.d/LIT-518.md). Both are
right. The first fine-tunes before pruning and the second evaluates a
pretrained model without fine-tuning. Varying only that order reproduces both
outcomes in one experiment, which makes the order of operations the finding
rather than either result.

The consequence worth carrying: **fine-tuning writes into the small singular
directions.** If alignment lives there, removing them can raise a task metric
and remove the alignment at the same time, and a reasoning benchmark will not
show you the second thing.

## Why `Active` on one paper

Three instruments inside it agree — departure from the Marchenko-Pastur
prediction, overlap with the activation covariance at 3σ, and benchmark
damage — and they are independent of each other. The instruction that follows
is to run a measurement rather than to adopt a technique, and the measurement
is cheap. A record that waits for replication before telling people to check
something is recommending they not check it.

## Conditions

**Zeroing is not quantizing, and this is the practice's real limit.** Every
result here removes directions outright. Methods that matter mostly represent
them at lower precision instead, and nobody has drawn the damage curve
against bit-width. Read this as "find out what the small end is doing", not
as "the small end cannot be compressed".

**The matrix-type findings are not identical across models.** Llama's
Down-Projection shows no increased activation overlap where Pythia's does; the
authors speculate about GLU placement and leave it open. Treat the square/
non-square split as the robust part and the per-matrix list as indicative.

**Three models, no seeds on the ablations.** BERT, Pythia-410M and
Llama-3.1-8B, one run per cell except the BERT fine-tuning experiment.

**It cuts against a convenience, not against Eckart-Young.** The truncated SVD
really is the optimal low-rank approximation in Frobenius norm. What this
says is that the quantity being optimized was chosen for tractability, and the
model's behaviour is ordered differently. [SOTA-318](SOTA-318.md) chooses *how
much* rank per matrix from the magnitude spectrum and is the right companion;
neither replaces the other.

**What to rank by instead, for the output head.** [LIT-926](../literature.d/LIT-926.md) truncated the
unembedding of ten models without retraining. At 20% of the rank, ranking
directions by their expected Fisher term on calibration text raised the loss
0.07–0.28 nats less than random truncation, in all ten models (at 5% of the
rank, not established in three), and whitened truncation, which keeps
the directions the hidden states occupy, did better still in eight or nine
of ten depending on the share (§5.1, Appendix E.4). That is one matrix and no retraining.

## Known implementations

None. The analysis code is published; no compression pipeline in this record
is known to apply the check.
