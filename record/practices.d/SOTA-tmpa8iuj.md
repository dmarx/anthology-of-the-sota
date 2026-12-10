---
status: Proposed
promote_when: >-
  A Kronecker-factored optimizer (K-FAC, Shampoo or a descendant) run with
  and without momentum at the same batch policy, learning rate tuned per
  arm, on more than one problem and more than one run per arm, reporting
  loss against wall-clock; from a group other than K-FAC's authors, or at a
  scale above the 2006 autoencoders. What would not satisfy it: a
  Kronecker-factored optimizer that uses momentum and beats a baseline,
  which does not isolate the momentum, or a statement that momentum
  "slightly improved" convergence without the comparison.
consensus: unreplicated
consensus_note: >-
  Two groups say it: K-FAC's authors with an ablation (LIT-tmp5wimr), and
  Shampoo's with one sentence and no figure (LIT-tmpq1m62). The ablation
  that holds the batch policy fixed is one problem; the momentum forms
  differ between the two. Nobody in the record disputes it.
title: 'Give a Kronecker-factored preconditioner momentum'
version: 1
tags:
- training-optimization
date: '2026-12-10'
source:
# LIT-tmp5wimr holds the measurement: momentum-free K-FAC against K-FAC and
# Nesterov SGD on three autoencoders (Figure 10, §13), and the one-iterate
# comparison of Figure 7. LIT-tmpq1m62 adds momentum to Shampoo and reports
# that it "slightly improved" convergence, with no figure.
- LIT-tmp5wimr
- LIT-tmpq1m62
introduced_by:
- LIT-tmp5wimr
implementations: []
summary: >-
  Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md); Gupta, Koren and Singer (2018),
  [LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md). Without its momentum, K-FAC "wasn't significantly faster"
  than Nesterov SGD on three deep autoencoders; with it, much faster. On
  the one problem where both K-FAC arms used the same batch schedule
  (CURVES), the momentum-free run ended above the baseline. K-FAC's
  momentum is a two-dimensional solve under the exact Fisher, Shampoo's an
  ordinary average at 0.9. Training error, one curve per arm.
---
<!-- inactive-ok-file: SOTA-tmp2ijan — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpa8iuj: Give a Kronecker-factored preconditioner momentum

## What to do

Do not run a Kronecker-factored preconditioner as a bare preconditioned
gradient step. Add momentum, in one of the two forms the record has:

- **K-FAC's**: take δ = αΔ + μδ₀, where Δ is the preconditioned direction
  and δ₀ the previous step, and choose α and μ together by minimizing the
  quadratic model under the exact mini-batch Fisher ([LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) §7). This
  needs the rescaling of [SOTA-tmp2ijan](SOTA-tmp2ijan.md) and two extra forward passes, and it
  sets the momentum coefficient on the fly, with no schedule.
- **Shampoo's**: precondition an exponential average of the gradients,
  Ḡ_t = αḠ_t−1 + (1 − α)G_t with α = 0.9 ([LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md) §6).

## Why

**Without it K-FAC was not faster than momentum SGD.** [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) ran
three deep autoencoders (CURVES, MNIST, FACES), training error against
wall-clock, one GTX 580, against Nesterov SGD tuned by Sutskever et al.'s
prescription. With momentum, K-FAC's per-iteration progress was "orders of
magnitude higher" and its per-second progress "much higher". Without it,
"K-FAC wasn't significantly faster than the baseline (which itself used a
strong form of momentum)" (§13).

**One problem holds the batch policy fixed.** In Figure 10 the momentum-free
K-FAC on CURVES uses the same exponentially growing batch as the K-FAC arms,
and at 7,000 seconds its training error is about 0.115, against about 0.10
for Nesterov SGD and about 0.073 for block-tridiagonal K-FAC with momentum
(read from the log-scale plot, approximate; one curve per arm). On MNIST and
FACES the momentum-free arm ran at a fixed batch of 6,000 while K-FAC with
momentum ran the growing schedule, so there the momentum is confounded with
the batch policy, and the paper's sentence covers all three.

**At one iterate it doubled the step's value.** Figure 7 (iteration 500 of
the MNIST autoencoder) shows the best one-step improvement in the objective
at about 13.8×10⁻³ with momentum and 6.9×10⁻³ without, both rescaled, both
near damping γ = 10⁻³ (read from the plot, approximate).

**It is how K-FAC uses larger batches.** On MNIST at fixed batches of 2,000,
4,000 and 6,000 (Figure 9), K-FAC with momentum turns batch size into
per-iteration progress "superlinearly", and without momentum "linear or
slightly sublinear". §7 puts the acceleration where the gradient's noise is
low relative to its signal, early in training or at large batch.

**Shampoo's authors say the same and show nothing.** [LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md) added
momentum at α = 0.9 to every experiment and reports that it "slightly
improved the convergence of the algorithm, as is the case with many other
first-order stochastic methods" (§6). There is no run without it.

## Conditions

**The two momenta are different mechanisms.** K-FAC's authors say theirs
works by building up a better solution to the exact quadratic model over
many iterations, compensating for the inexactness of the factored Fisher,
and that with a more exact approximation its benefit "would have likely
been much smaller" (§13). They also report that for SGD the conventional
momentum "performs significantly better" than theirs. So the K-FAC result
supports K-FAC's form, and the record's only evidence for Shampoo's form is
an assertion.

**The setting.** Fully-connected autoencoders from 2006, training error
only, a batch schedule that reaches the full training set by iteration 500,
the lower of the current and Polyak-averaged iterate reported at each
point, no repeats and no error bars. Nothing here is a transformer or a
held-out metric.

**Not a claim about the class.** [SOTA-165](SOTA-165.md) recommends matrix preconditioning
over entrywise scaling, and the members its evidence ([LIT-156](../literature.d/LIT-156.md)) ranks
fastest, Muon and SOAP, both carry momentum by construction. This practice
is narrower: within a
Kronecker-factored method, momentum is not optional.

## Source

Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) — [ARXIV-1503.05671](https://arxiv.org/abs/1503.05671).
Gupta, Koren and Singer (2018), [LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md) — [ARXIV-1802.09568](https://arxiv.org/abs/1802.09568).

## Known implementations

- The K-FAC authors' MATLAB code (cs.toronto.edu/~jmartens/docs/KFAC3-MATLAB.zip).
