---
status: Proposed
promote_when: >-
  A second group comparing per-coordinate adaptive steps with a tuned global
  schedule on a sparse, high-dimensional linear model trained online, with
  the stepsize of each arm tuned by the same procedure and the variance
  across runs reported. FTRL-Proximal's production results (McMahan et al.,
  2013) are the obvious candidate once filed, if they hold that comparison.
  What would not satisfy it: AdaGrad or Adam beating SGD on a neural
  network, which is a different setting and a different claim, or a library
  defaulting to per-coordinate rates, which is adoption.
consensus: unassessed
consensus_note: >-
  The record holds one group's experiments (LIT-tmp5q4ao). McMahan and
  Streeter (2010) proposed "a very similar" algorithm concurrently, and
  per-coordinate rates are widely used in large-scale click prediction, but
  neither paper is in the record, and use is not a reading of the field's
  judgement (DP-005). Not assessed rather than guessed.
title: 'For a high-dimensional sparse linear model trained online, give each coordinate its own step size from its accumulated squared gradients'
version: 1
tags:
- training-optimization
date: '2026-12-10'
source:
# LIT-tmp5q4ao holds both the regret bound that motivates the per-coordinate
# step and the only comparisons in the record: four linear tasks, one pass,
# against RDA, FOBOS, Passive-Aggressive and AROW.
- LIT-tmp5q4ao
introduced_by:
# The same paper, published with McMahan and Streeter's concurrent and
# independent proposal (COLT 2010), which is not in the record.
- LIT-tmp5q4ao
implementations: []
summary: >-
  Duchi, Hazan and Singer (2011), [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) — AdaGrad. Divide each
  coordinate's step by the root of its own accumulated squared gradients,
  so a rare feature takes a large step when it appears. On four sparse
  linear tasks trained in one online pass it beat non-adaptive dual
  averaging and FOBOS everywhere (RCV1 ECAT test error 0.044 against
  0.051), and lost to Passive-Aggressive on MNIST and to AROW on census
  income. One group; linear, convex models only.
extended_by:
- SOTA-tmp17tv3
---
<!-- inactive-ok-file: SOTA-tmp17tv3, SOTA-tmpbo2xe — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpxfh72: For a high-dimensional sparse linear model trained online, give each coordinate its own step size from its accumulated squared gradients

## What to do

When training a linear model over a very large, sparse feature space one
example at a time (text n-grams, hashed categorical features), replace a
single global step schedule with a per-coordinate one. Keep for each
coordinate i the root of its accumulated squared gradients,
s_i = √(Σ_t g²_t,i), and step that coordinate by η / (δ + s_i). The
accumulator only grows. With an ℓ1 penalty, the per-coordinate step goes
inside dual averaging; [SOTA-tmp17tv3](SOTA-tmp17tv3.md) is that choice. How to set δ is
[SOTA-tmpbo2xe](SOTA-tmpbo2xe.md), which the paper never measures.

Still tune the global η. Nothing here shows that the per-coordinate form
makes it insensitive.

## Why

**The bound says where to spend step size.** [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) derives the
diagonal metric that minimizes the gradient term of an online regret bound
over a trace budget, and the answer is each coordinate scaled by the root
of its own gradient history (§3, Eq. 12). AdaGrad uses the running version
of that answer. Its regret is within a domain-dependent factor of the best
diagonal metric chosen in hindsight (Theorem 5, Corollaries 1 and 6), and on
sparse heavy-tailed features its bound is O(max{log d, d^(1−α/2)} √T)
against O(√(dT)) for online gradient descent (§1.3). Both are upper bounds,
so this is a reason to expect the result, not the result.

**The comparisons**, all from [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) §6, linear models, one example
per step, one pass:

- **RCV1** (about 2M bigram features, hinge loss with ℓ1, each row the mean
  of four 75/25 splits, Table 1): AdaGrad-RDA test error 0.044, 0.053, 0.040
  and 0.035 on ECAT, CCAT, GCAT and MCAT, against non-adaptive RDA's 0.051,
  0.064, 0.046 and 0.037, FOBOS's 0.058, 0.111, 0.056 and 0.056, and AROW's
  0.049, 0.061, 0.044 and 0.039. The paper says the adaptive methods beat
  the non-adaptive ones "in every test with the RCV1 corpus".
- **ImageNet ranking** (15,000 per-class linear rankers on 10,000
  sparse visterm features, four sets per algorithm, Table 2): average
  precision 0.6022 against RDA's 0.5042, PA's 0.5581 and AROW's 0.5813.
  AROW leads at precision-at-1 to 10 (0.8597 against 0.8502 at 1).
- **MNIST** through 30,000 Gaussian-kernel features (Table 3): AdaGrad-RDA
  0.066 against RDA's 0.108, but Passive-Aggressive is lower, at 0.062.
- **Census income** (4,001 binary features, ten shuffles, Table 4): on the
  full training set AdaGrad-RDA 0.047 against RDA's 0.050 and PA's 0.048.
  AROW, which is also adaptive, is lowest at every training fraction, 0.044
  on the full set.

Against the non-adaptive versions of the same base algorithm, the adaptive
one wins on all four tasks. Against the best non-adaptive method of a
different kind, it loses once (MNIST). Against AROW, the adaptive
second-order baseline, it wins on RCV1 and in average precision and loses on
census and in top-k precision. The claim this practice can carry is the
first one.

## Conditions

**Linear, convex and one example at a time.** Every experiment is a linear
predictor on a convex loss, updated per example, in one pass. Nothing in
[LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) is a neural network, a minibatch or a comparison with momentum
SGD. Adam's per-parameter scaling ([SOTA-001](SOTA-001.md)) descends from this, and none of
this evidence bears on it.

**The stepsize is still tuned.** The abstract says the method
"significantly simplifies setting a learning rate"; the ImageNet experiment
cross-validates "the choice of initial stepsize for each algorithm" (§6.2),
and no experiment varies η to show lower sensitivity. How the adaptive
variants' η was set on RCV1, MNIST and census is not stated. The
non-adaptive baselines' stepsizes on RCV1 were picked by running several
passes and keeping the fewest training mistakes.

**Variance is asserted, not shown**: "on the order of 10⁻⁵" for ImageNet and
10⁻⁶ for census. MNIST's run count is not given.

**The step only shrinks.** The accumulator never forgets, which is what the
proof needs (§2, Eq. 14) and what makes a coordinate's step fall
monotonically. On non-stationary data that is a cost the paper does not
discuss. An exponentially forgetting accumulator is a different algorithm
and loses the guarantee, which is the defect [LIT-018](../literature.d/LIT-018.md) found in Adam's proof.

**One group.** McMahan and Streeter's concurrent algorithm and the later
FTRL-Proximal work are not in the record.

## Source

Duchi, Hazan and Singer (2011), [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) — JMLR 12, 2121–2159.

## Known implementations

-
