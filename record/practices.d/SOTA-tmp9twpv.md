---
status: Deferred
promote_when: >-
  An ablation within a Kronecker-factored curvature optimizer of (a) damping
  each factor by π-weighted √γ against adding the exact Tikhonov term to the
  Kronecker product, and (b) adapting γ separately from the trust-region λ
  against tying them, each measured over a training run on more than one
  problem with more than one run per arm. What would not satisfy it: K-FAC
  results that use this damping throughout, which cannot separate it from
  the rest of the method.
consensus: unassessed
consensus_note: >-
  The record holds the authors' assertion and no measurement (LIT-tmp5wimr,
  §6.3 and §6.6). Not assessed.
title: 'Damp each Kronecker factor separately, weighted by the ratio of their mean eigenvalues, with a strength adapted apart from the trust-region λ'
version: 1
tags:
- training-optimization
- model-stability
date: '2026-12-10'
source:
# LIT-tmp5wimr states both halves (§6.3, §6.6) and supports them only by
# the authors' experience; no figure or table isolates either.
- LIT-tmp5wimr
introduced_by:
# Heskes (2000), not in the record, added a fixed γI to each factor by
# hand. The π weighting and the separate adaptation of γ are K-FAC's.
- LIT-tmp5wimr
implementations: []
summary: >-
  Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md). Add π√γ·I to the activation
  factor and (√γ/π)·I to the output-gradient factor, with π² the ratio of
  their mean eigenvalues, so the damped block stays one Kronecker product;
  and adapt γ by its own greedy search rather than tying it to the
  Levenberg-Marquardt λ. The paper says the factored form "often works
  better than the exact version" for reasons "still somewhat mysterious",
  and shows no figure for either half.
---
<!-- inactive-ok-file: SOTA-tmp2ijan — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp9twpv: Damp each Kronecker factor separately, weighted by the ratio of their mean eigenvalues, with a strength adapted apart from the trust-region λ

## What to do

In a Kronecker-factored curvature preconditioner (K-FAC), damp the two
factors of each layer's block separately instead of adding a multiple of
the identity to their product:

(Ā + π√γ·I) ⊗ (G + (√γ/π)·I), with π = √[(tr Ā / (d_in + 1)) / (tr G / d_out)]

so π² is the ratio of the factors' mean eigenvalues ([LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md), §6.3,
the trace-norm choice). Keep γ as its own quantity: start it at √(λ + η)
and every T₂ = 20 iterations try γ, ω₂γ and γ/ω₂ and keep whichever gives
the lowest value of the quadratic model after rescaling (§6.6). Adapt the
trust-region λ by its Levenberg-Marquardt rule independently.

## Why

**The factored form keeps the inverse cheap.** Adding (λ + η)I to
Ā ⊗ G gives a sum of two Kronecker products, which has no simple inverse,
and for the block-tridiagonal approximation no efficient one is known
([LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) §6.3). Damping each factor keeps one Kronecker product, so the
per-factor inverses still apply. The cross terms this adds are the
residual, and π is the choice that minimizes a triangle-inequality bound on
it.

**It is said to work better, and nobody knows why.** "We have found that
this factored approximate Tikhonov approach, which was originally motivated
by computational concerns, often works better than the exact version (eqn.
6) in practice. The reasons for this are still somewhat mysterious to us"
(§6.3). No experiment compares the two.

**A separate γ is said to prevent failures.** λ's job is to keep the
quadratic model trustworthy, and γ's is to make the proposal Δ as good an
approximation to the model's optimum as possible, so that the rescaling of
[SOTA-tmp2ijan](SOTA-tmp2ijan.md) is "as benign as possible" (§6.6). The authors report that
tying them fails in "certain failure cases" and that a larger multiple on
the approximate Fisher gives a more conservative but more useful proposal,
"which is what we observe happens in practice". §11 adds that a good γ
"will change significantly over the course of optimization". None of the
three statements has a figure or a number.

## Conditions

**Unmeasured, both halves.** The only figure about damping in the paper,
Figure 7, sweeps γ at one iterate to show the rescaling ([SOTA-tmp2ijan](SOTA-tmp2ijan.md)), not
the factored form against the exact one or the separate adaptation against
a tied one.

**The setting.** Fully-connected autoencoders, training error, MATLAB on
one GPU. The method's other elements were always on. The constants
(T₂ = 20 and the multiplier ω₂) are the authors' settings, not tuned
results.

**What would change the reading.** If the factored form's advantage is the
reason the authors suggest, that "the inverse of the product of two
quantities is often most robustly estimated as the inverse of the product
of their individually regularized estimates", then it should hold for any
Kronecker-factored preconditioner, Shampoo's included. Nothing in the record
tests that, and Shampoo ([LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md)) adds εI to each factor's
accumulator at initialization without the π weighting.

## Source

Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) — [ARXIV-1503.05671](https://arxiv.org/abs/1503.05671).

## Known implementations

- The authors' MATLAB code (cs.toronto.edu/~jmartens/docs/KFAC3-MATLAB.zip).
