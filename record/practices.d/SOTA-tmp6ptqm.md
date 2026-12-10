---
status: Deferred
promote_when: >-
  A study that labels heads from weight statistics (composition scores,
  OV-circuit eigenvalue signs or another copying measure) both raw and
  against a random-matrix baseline, in models larger than two attention-only
  layers, and checks the labels against causal tests such as ablating or
  patching the heads, reporting how often each version agrees. What would
  NOT meet it: another paper that uses the baseline, or that finds heads
  with mostly positive eigenvalues, which is use of the statistic and not
  a check of it.
consensus: unassessed
consensus_note: >-
  One group states and uses it (LIT-tmp5kwmu). LIT-543 scores composition
  with the same measure in training dynamics, which is uptake. Nobody in
  the record has compared labels read with and without the baseline, or
  checked the eigenvalue statistic against inspection beyond the one model
  the framework paper reports. Read as of 2026-12.
title: 'Read a weight-based head statistic, such as a composition score or the sign balance of OV eigenvalues, against its value for random matrices of the same shapes, and confirm it by inspecting the weights'
version: 1
tags:
- analysis-and-evaluation
- attention-techniques
date: '2026-12-10'
source:
# LIT-tmp5kwmu (framework) subtracts the random expectation from its
# composition scores, compares OV eigenvalues with their symmetric spread
# at initialization, checks 10 of 12 copying heads against inspection,
# and states that positive eigenvalues are evidence of copying, not proof.
- LIT-tmp5kwmu
introduced_by:
- LIT-tmp5kwmu
implementations: []
summary: >-
  Elhage et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md). Statistics computed from a head's
  weights have a value at random that is not zero: most pairs of heads
  compose less than random matrices of the same shapes do, and the OV
  eigenvalues of a randomly initialized head are spread symmetrically
  between positive and negative. Read a score as its distance from that
  baseline. And confirm the label by inspecting the expanded weights,
  because matrices with all positive eigenvalues can still lower a token's
  own logit. One toy model, no comparison of readings.
---
<!-- inactive-ok-file: SOTA-tmpjh40z, SOTA-tmpn11ia, SOTA-tmps4rkt — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp6ptqm: Read a weight-based head statistic, such as a composition score or the sign balance of OV eigenvalues, against its value for random matrices of the same shapes, and confirm it by inspecting the weights

## What to do

When you label heads from their weights rather than from their behaviour:

1. **Compute the statistic's value for random matrices of the same
   shapes**, empirically, and report each head's score as its excess over
   that. For a composition score between heads `h1` and `h2`, sample random
   matrices shaped like `W_QK^{h2}` and `W_OV^{h1}` and compute the same
   normalized norm. For the sign balance of a head's OV-circuit eigenvalues,
   compare with the same head at initialization, where the spread is
   symmetric.
2. **Confirm the label by inspection** before relying on it: look at the
   largest entries of the expanded circuit (`W_U W_OV W_E` for copying),
   or at its diagonal, or at how often a token is among the tokens its own
   presence most raises.
3. **State what a positive result means.** Mostly positive OV eigenvalues
   mean the head "copies on average". They do not mean every token raises
   its own logit.

## Why

**A raw composition score has a large random baseline, and most real
scores sit below it.** The framework paper ([LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), "Analyzing a
Two-Layer Model") scores Q-, K- and V-composition between heads as the
Frobenius norm of the relevant product divided by the product of the
norms, for K-composition `‖W_QK^{h2} W_OV^{h1}‖_F / (‖W_QK^{h2}‖_F
‖W_OV^{h1}‖_F)`, and "by default, we subtract off the empirical expected
amount for random matrices of the same shapes (most attention heads have a
much smaller composition than random matrices)". Without the subtraction
a reader has no way to tell a pair that composes from a pair that happens
to share a subspace by chance, and the scale of the number means nothing.

**Eigenvalue sign is only informative against the symmetric spread at
random.** For a random matrix "we expect to have an equal number of
positive and negative eigenvalues, and for many to be complex"; the paper
reports that the OV circuits of its randomly initialized model look like
the Ginibre distribution, positive-negative symmetric ("Detecting Copying
Behavior"). Copying requires positive eigenvalues, so a head whose
eigenvalues lean far positive has moved away from that baseline in the
direction copying predicts. In one one-layer model with 12 heads, "10 out
of 12 heads are significantly copying", which "agrees with qualitative
inspection of the expanded weights".

**The statistic is not the property.** The same section says positive
eigenvalues are "quite strong evidence of copying" and that they
"shouldn't be considered a dispositive proof". Eigenvectors need not be
orthogonal, so "there can be matrices with all positive eigenvalues that
actually map some tokens to decreasing the logits of that same token". The
paper offers other formalizations (the diagonal of the circuit, and how
often a token most increases its own probability) and notes they are
linked, since the eigenvalues sum to the trace, which is the sum of the
diagonal. None is "a fully robust formalization". That is why step 2 is
part of the instruction: the framework paper's own copying claim rests on
the statistic and the inspection agreeing.

## Conditions

**One model, one statistic, no comparison.** The copying result is one
one-layer attention-only model; the composition scores are one two-layer
model. Nobody has measured how often a label read without the baseline, or
without inspection, is wrong. The instruction rests on the paper's own
reasoning about what the numbers mean.

**The published composition figure was wrong for another reason.** It came
from a library that applied a trace identity to a Frobenius norm, and the
wrong measure picked out the induction circuit more cleanly than the right
one. A random baseline does not catch an implementation error; see
[SOTA-tmpn11ia](SOTA-tmpn11ia.md).

**The empirical baseline depends on how "random" is drawn.** The paper says
it subtracts "the empirical expected amount" and does not say from which
distribution the random matrices are drawn. A baseline drawn at the model's
initialization scale and one drawn at the trained weights' scale need not
agree; say which you used.

**The same move on another object.** [SOTA-tmps4rkt](SOTA-tmps4rkt.md) reads the overlap of
a mixture-of-experts model's expert subspaces against the value for
independent random subspaces, d/D, which is this instruction applied to
experts rather than heads.

**It does not reach MLPs or larger models directly.** Every statistic here
is on attention-only models of at most two layers, with layer norm folded
into the weights "up to a variable scaling". In a model with layer norm,
that per-position scale is outside the weights and the statistic ignores
it.

**A positive eigenvalue check is not a test of a mechanism by itself.** The
paper uses the same statistic on the K-composition term to support its
account of induction heads and answers the charge of circularity (the heads
were selected for large composition, and large need not mean positive). It
is supporting evidence; [SOTA-tmpjh40z](SOTA-tmpjh40z.md) says what else to check.

## Source

Elhage, Nanda, Olsson et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), read as [NOTE-tmpv5q8o](../notes.d/NOTE-tmpv5q8o.md).

## Known implementations

-
