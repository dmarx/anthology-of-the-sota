---
status: Proposed
promote_when: >-
  An ablation of the rescaling across a training run rather than at one
  iterate: K-FAC (or another Kronecker-factored curvature method) with and
  without the exact-Fisher step length, each with its damping tuned, on
  more than one problem, reporting loss against wall-clock with more than
  one run per arm. A result from a group other than the method's authors
  would also move consensus. What would not satisfy it: another K-FAC
  result that uses the rescaling throughout and beats a first-order
  baseline, which does not isolate it.
consensus: unreplicated
consensus_note: >-
  One group, one figure (LIT-tmp5wimr, Figure 7): a single iterate of a
  single autoencoder. Nobody in the record contests it, and nobody else in
  the record has measured it.
title: 'Rescale a Kronecker-factored curvature step with a quadratic model under the exact mini-batch Fisher rather than taking it raw'
version: 1
tags:
- training-optimization
- model-stability
date: '2026-12-10'
source:
# LIT-tmp5wimr proposes the rescaling (§6.4) and holds its one measurement
# (Figure 7): one-step improvement against damping strength, with and
# without rescaling, at iteration 500 of the MNIST autoencoder.
- LIT-tmp5wimr
introduced_by:
- LIT-tmp5wimr
implementations: []
summary: >-
  Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md). A step from the Kronecker-factored
  inverse alone is "a very poor update": at one iterate of the MNIST
  autoencoder it improves the objective only at very strong damping, and
  then by about a fifth of what the same step achieves once its length is
  chosen by a quadratic model under the exact mini-batch Fisher (read from
  Figure 7, approximate). The rescaling costs about one extra
  Fisher-vector product and is what K-FAC's momentum is built on. One
  iterate, one problem, one group.
---
<!-- inactive-ok-file: SOTA-168, SOTA-tmp9twpv, SOTA-tmpa8iuj — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp2ijan: Rescale a Kronecker-factored curvature step with a quadratic model under the exact mini-batch Fisher rather than taking it raw

## What to do

When you precondition with a Kronecker-factored approximation to the Fisher
(K-FAC), treat its output Δ as a direction, not as the step. Choose the
step length α by minimizing the local quadratic model under the **exact**
Fisher, estimated on the current mini-batch, plus the damping and ℓ2 terms:

α* = −∇hᵀΔ / (Δᵀ F Δ + (λ + η)‖Δ‖²)

and take δ = αΔ. The product Δᵀ F Δ needs one Fisher-vector product, which
[LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) computes at about half the usual cost (Appendix C). K-FAC's
momentum extends this to a two-dimensional solve over the new direction and
the previous step (§7); [SOTA-tmpa8iuj](SOTA-tmpa8iuj.md) is that instruction, and the momentum
in that form depends on this rescaling.

## Why

**The factored inverse is a poor quadratic model on its own.** [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md)
§6.4 says the rescaling "effectively compensates for the intrinsic
inaccuracy" of the approximate model by falling back on the exact Fisher for
a single scalar, which a mini-batch can estimate well. With it, K-FAC is
Hessian-free optimization preconditioned by the factored Fisher and run for
one conjugate-gradient step.

**One iterate, eight decades of damping.** Figure 7 takes the network at
iteration 500 of block-tridiagonal K-FAC on the MNIST autoencoder and plots
the one-step improvement in the objective against the strength γ of the
factored damping, from 10⁻⁷ to 10¹. Read from the plot, so approximate:

- **raw Δ** (no rescaling, no momentum) makes the objective worse for every
  γ below about 0.5, and its best improvement is about 1.5×10⁻³, near γ = 1
- **rescaled Δ** (no momentum) improves the objective at every γ plotted,
  and peaks at about 6.9×10⁻³ near γ = 10⁻³
- **rescaled with K-FAC's momentum** peaks at about 13.8×10⁻³, also near
  γ = 10⁻³

So the best rescaled step improved the objective about 4.5 times as much as
the best raw one, at a damping three decades weaker. The paper's own
summary: Δ "without being re-scaled, is a very poor update to θ, and won't
even give any improvement in the objective function unless the strength of
the factored Tikhonov damping terms is made very large" (§6.4), and basic
Tikhonov damping "is incapable of producing high quality updates by itself,
even when γ is chosen optimally at each iteration" (§11).

## Conditions

**One iterate of one problem.** The figure is a cross-section at iteration
500 of the MNIST autoencoder, one network, one mini-batch, one run. Nothing
measures the rescaling's effect over a whole run, on CURVES or FACES, or on
anything other than a fully-connected autoencoder from 2006.

**It needs Fisher-vector products** with the model, by forward-mode or
Gauss-Newton products. The paper computes them on a quarter of the
mini-batch (§8). An implementation that has only the factored inverse
cannot do this.

**It does not compare other step-length rules.** A line search, a learning
rate tuned on the raw step, or a trust region on the raw step are not
tested. The claim is against the raw step at fixed damping, not against
every way of choosing a length.

**Specific to K-FAC as published.** Shampoo ([LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md)) and SOAP
([LIT-157](../literature.d/LIT-157.md)) take the preconditioned gradient with a learning rate and no
exact-curvature model, and the record's evidence that they work ([SOTA-165](SOTA-165.md),
[SOTA-168](SOTA-168.md)) does not depend on this. The instruction is for curvature
preconditioners that approximate the Fisher; it says nothing about
gradient-statistics preconditioners.

The separately adapted damping of [SOTA-tmp9twpv](SOTA-tmp9twpv.md) exists to make this
rescaling "as benign as possible" (§6.6).

## Source

Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) — [ARXIV-1503.05671](https://arxiv.org/abs/1503.05671).

## Known implementations

- The authors' MATLAB code (cs.toronto.edu/~jmartens/docs/KFAC3-MATLAB.zip).
