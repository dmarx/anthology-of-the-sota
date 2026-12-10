---
status: Deferred
promote_when: >-
  A training comparison of a Kronecker-factored optimizer built on the
  sampled (Monte-Carlo) Fisher against the same optimizer built on the
  empirical Fisher, everything else held, on more than one problem with
  more than one run per arm, reporting loss against wall-clock (the
  empirical version saves a backward pass). What would not satisfy it: a
  further demonstration that the two matrices differ, which LIT-768 already
  gives and which says nothing about which trains faster, or results on
  diagonal preconditioners.
consensus: unassessed
consensus_note: >-
  The paper that states it defers to the authors' earlier work and
  experience (LIT-tmp5wimr, footnote 3 and §11); that work is not in the
  record. Povey et al. (2015), also not in the record, built a concurrent
  Kronecker method on the empirical Fisher. Not assessed.
title: "Build a Kronecker-factored Fisher's output-gradient factor from targets sampled from the model, not from the training labels"
version: 1
tags:
- training-optimization
date: '2026-12-10'
source:
# LIT-tmp5wimr states it and builds K-FAC on it, citing earlier work rather
# than measuring it. LIT-768 shows the two choices give different matrices
# under the Kronecker factorization and that only the sampled one converges
# to the GGN in the exact case; it runs no training.
- LIT-tmp5wimr
- LIT-768
introduced_by:
# Within the record, K-FAC is where the instruction is first stated. The
# argument against the empirical Fisher is older (Martens, 2010 and 2014),
# and neither is in the record.
- LIT-tmp5wimr
implementations: []
summary: >-
  Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md), with Dangel et al. (2025),
  [LIT-768](../literature.d/LIT-768.md). Compute the output-gradient factor G from one extra backward pass
  with targets drawn from the model's own predictive distribution (the true
  Fisher), not from the training labels (the empirical Fisher). K-FAC's
  analysis and its equivalence to the Gauss-Newton matrix need the sampled
  version, and the tutorial shows that only it stays tied to the GGN in a
  case where K-FAC is exact. Neither paper compares the two in training.
---
<!-- inactive-ok-file: SOTA-439 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp9ivel: Build a Kronecker-factored Fisher's output-gradient factor from targets sampled from the model, not from the training labels

## What to do

In a Kronecker-factored curvature preconditioner of the K-FAC kind, compute
the output-gradient statistics G = E[g gᵀ] by backpropagating from targets
sampled from the model's own predictive distribution, one sample per case,
rather than recycling the gradient of the loss on the training labels. That
costs one extra backward pass on the part of the batch used for statistics
([LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) computes them on an eighth of it, §8).

## Why

**K-FAC's analysis assumes it.** [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) defines the Fisher with y drawn
from the model (§5). Using the training labels instead "would perhaps give
an approximation to a quantity known as the 'empirical Fisher information
matrix', which lacks the previously discussed equivalence to the Generalized
Gauss-Newton matrix, and would not be compatible with the theoretical
analysis performed in Section 3.1 (in particular, Lemma 4 would break
down)" (footnote 3). That is an argument about what the approximation
approximates.

**The two give different matrices, even where K-FAC is exact.** [LIT-768](../literature.d/LIT-768.md)
works the three flavours through one scaffold, in which only the
backpropagated vectors change. On a deep linear network with square loss
and arbitrary data, K-FAC of the GGN equals the GGN and the Monte-Carlo
(sampled) flavour converges to it as samples grow, but K-FAC of the
empirical Fisher does **not** equal the empirical Fisher, because its
backpropagated vector depends on the prediction. So the label-based choice
is not just a different target; its factorization is inexact in a case
where the sampled one is exact. [SOTA-439](SOTA-439.md) turns that case into a test.

**On training speed, the evidence is elsewhere and not here.** [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md)
says the empirical Fisher "would likely perform worse in practice" on the
findings of Martens (2010), and "doesn't work as well as the standard
Fisher in our experience" (§11), when distinguishing Povey et al.'s
concurrent method. No experiment in either paper runs both.

## Conditions

**Unmeasured in the record.** This is held at `Deferred` because the
claim that matters to a practitioner (which trains faster per second) has
no measurement in the record. The structural claim (which one approximates
the Fisher and the GGN) is solid and is [LIT-768](../literature.d/LIT-768.md)'s.

**The empirical version is cheaper.** It reuses the gradient's own backward
pass ([LIT-768](../literature.d/LIT-768.md)). A comparison per iteration would understate its case.

**Exponential-family outputs.** The equivalence with the GGN that the
sampled version keeps holds for losses that are negative log-likelihoods
with the network's output as the natural parameter, which covers squared
error and cross-entropy ([LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) §2.2).

**Not about Shampoo or Adam.** Shampoo's factors ([LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md)) are built
from the gradient of the loss on the labels, by design, and SOAP and Adam
use gradient statistics. This instruction is for preconditioners meant to
approximate the Fisher; it says nothing about those.

## Source

Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) — [ARXIV-1503.05671](https://arxiv.org/abs/1503.05671).
Dangel et al. (2025), [LIT-768](../literature.d/LIT-768.md) — [ARXIV-2507.05127](https://arxiv.org/abs/2507.05127).

## Known implementations

- The authors' MATLAB code (cs.toronto.edu/~jmartens/docs/KFAC3-MATLAB.zip).
