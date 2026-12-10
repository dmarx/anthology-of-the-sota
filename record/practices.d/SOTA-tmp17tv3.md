---
status: Proposed
promote_when: >-
  A comparison of adaptive dual averaging and adaptive mirror descent with
  ℓ1 on a sparse online problem that sweeps the ℓ1 weight for each and
  compares their test-error-against-sparsity curves, from any group, with
  run-to-run variance. What would not satisfy it: another table at a single
  shared ℓ1 weight, which compares the two at one point on two different
  curves, or more evidence that adaptive dual averaging beats non-adaptive
  dual averaging, which is SOTA-tmpxfh72's claim.
consensus: unreplicated
consensus_note: >-
  One group's table (LIT-tmp5q4ao, Table 1) for the comparison with
  adaptive mirror descent. That non-adaptive dual averaging is sparser than
  FOBOS is Xiao's (2010) argument, which is not in the record. Nobody in
  the record disputes either.
title: 'For a sparse online linear model, apply the ℓ1 penalty inside adaptive dual averaging (AdaGrad-RDA), not adaptive mirror descent'
version: 1
tags:
- training-optimization
date: '2026-12-10'
source:
# LIT-tmp5q4ao runs both adaptive base algorithms with ℓ1 on RCV1 (Table 1),
# and adaptive against non-adaptive dual averaging with ℓ1 or ℓ1/ℓ2 on
# MNIST and census income (Tables 3 and 4) and over a sparsity sweep
# (Figure 7).
- LIT-tmp5q4ao
introduced_by:
- LIT-tmp5q4ao
extends:
- SOTA-tmpxfh72
implementations: []
summary: >-
  Duchi, Hazan and Singer (2011), [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md). At one shared ℓ1 weight on
  RCV1, AdaGrad inside dual averaging and inside composite mirror descent
  (FOBOS) reach the same test error, and the dual-averaging model keeps
  about a third as many non-zero weights (0.086 against 0.238 on ECAT).
  Adaptive dual averaging is also sparser and more accurate than the
  non-adaptive version on MNIST and census. One table for the comparison
  that names the instruction; linear models, one pass.
---
<!-- inactive-ok-file: SOTA-tmpbo2xe, SOTA-tmpxfh72 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp17tv3: For a sparse online linear model, apply the ℓ1 penalty inside adaptive dual averaging (AdaGrad-RDA), not adaptive mirror descent

## What to do

When the per-coordinate steps of [SOTA-tmpxfh72](SOTA-tmpxfh72.md) are used to train a model
that should come out sparse, put the ℓ1 penalty inside regularized dual
averaging. Each coordinate is then soft-thresholded against the running
average of its gradients at its own rate:
x_t+1,i = sign(−ḡ_t,i) (ηt / H_t,ii) [|ḡ_t,i| − λ]₊ ([LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md), Eq. 19).
Do not apply it as a proximal step after each mirror-descent update
(adaptive FOBOS), which in the one comparison reached the same error with
far more non-zero weights. Coordinates whose gradient is zero can be
updated lazily when next touched (§5.1).

This builds on [SOTA-tmpxfh72](SOTA-tmpxfh72.md): it takes the per-coordinate step as given and
says where the ℓ1 term goes.

## Why

**The comparison with mirror descent is one table.** [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md)'s Table 1
(RCV1, about 2M bigram features, hinge loss, four 75/25 splits averaged, one
pass) gives test error and the proportion of non-zero weights:

| | AdaGrad-RDA | AdaGrad-FOBOS | RDA | FOBOS |
|---|---|---|---|---|
| ECAT | .044 (.086) | .044 (.238) | .051 (.099) | .058 (.194) |
| CCAT | .053 (.105) | .053 (.276) | .064 (.123) | .111 (.226) |
| GCAT | .040 (.080) | .040 (.225) | .046 (.092) | .056 (.183) |
| MCAT | .035 (.063) | .034 (.176) | .037 (.074) | .056 (.146) |

The two adaptive versions match on error to the third decimal, and the
dual-averaging one keeps 2.6 to 2.8 times fewer weights. The adaptive FOBOS
models are denser than the non-adaptive FOBOS ones, so adaptivity made
mirror descent less sparse while it made dual averaging more sparse.

**Adaptive dual averaging against the non-adaptive version** is better
supported, from the same paper. On MNIST with ℓ1/ℓ2 (Table 3), at
λ = 5·10⁻⁴ it reaches 0.100 test error with 57% of rows non-zero against
RDA's 0.138 with 88%, and at λ = 10⁻³ 0.137 with 14% against 0.192 with 53%.
On census income with ℓ1 (Table 4, ten shuffles, full training set), 0.049
with 3.7% non-zero against 0.051 with 5.0%. On ImageNet ranking it reaches
the highest average precision of the four algorithms with 73% of features
non-zero (Table 2). Sweeping λ from 10⁻⁸ to 10⁻¹ on RCV1 (§6.5, Figure 7),
the paper reports that once more than about 1% of coefficients are
non-zero, AdaGrad-RDA matches AROW, which is fully dense. That last is the
paper's reading of its plot, which this record did not inspect.

## Conditions

**One ℓ1 weight, chosen for a different algorithm.** The RCV1 weight was
"selected so that RDA achieved approximately 10% non-zero predictors" and
shared with FOBOS (§6.1). The text does not say the adaptive variants used
the same one, though the table implies it. A sparser FOBOS model at a
larger weight might match AdaGrad-RDA's sparsity at some cost in error,
and nothing here measures that. The comparison is two points, not two
curves.

**Only RCV1 has adaptive FOBOS.** MNIST, census and ImageNet run dual
averaging only.

**The theory asks for a large δ here.** The dual-averaging regret bound
needs δ ≥ max_t ‖g_t‖∞ (§3, just before Theorem 5), unlike the mirror-descent
form, which works for any δ ≥ 0. The paper does not say what δ its
dual-averaging runs used. [SOTA-tmpbo2xe](SOTA-tmpbo2xe.md) is the δ question.

**Linear, convex, one example per step, one pass**, as for [SOTA-tmpxfh72](SOTA-tmpxfh72.md).
Variance is asserted at 10⁻⁵ to 10⁻⁶ and not shown.

## Source

Duchi, Hazan and Singer (2011), [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) — JMLR 12, 2121–2159.

## Known implementations

-
