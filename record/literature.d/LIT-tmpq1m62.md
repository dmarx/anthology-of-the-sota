---
status: Active
title: 'Shampoo: Preconditioned Stochastic Tensor Optimization'
version: 1
tags:
- training-optimization
date: '2026-12-09'
published: '2018-02-26'
arxiv: '1802.09568'
first_author: 'Gupta'
keywords:
- 'preconditioning'
- 'adaptive-regularization'
- 'kronecker-product'
- 'tensor-optimization'
- 'online-convex-optimization'
- 'regret-bound'
- 'adagrad'
- 'shampoo'
compared_against:
- LIT-001
extends:
- LIT-tmp5q4ao
summary: >-
  Gupta, Koren and Singer (2018), [ARXIV-1802.09568](https://arxiv.org/abs/1802.09568). Keep one accumulated
  second-moment matrix per tensor dimension, L = ΣGGᵀ and R = ΣGᵀG, and
  step along L^(-1/4) G R^(-1/4) (exponent -1/2k for an order-k tensor). The
  Kronecker product of the two factors dominates full-matrix AdaGrad's up
  to a rank factor, which gives an O(√T) regret bound in the convex online setting. The
  experiments are four small models (1.65M–13.5M parameters, CIFAR and
  LM1B) against SGD with momentum, Adam and AdaGrad, one run each, with
  the comparison shown only as curves. On LM1B, Shampoo's steps per second are
  28.7% below SGD's (3.509 against 4.919), which the abstract calls
  "comparable".
extended_by:
- LIT-Vyas-2024-157
- LIT-Shi-2023-158
---

<!-- inactive-ok-file: SOTA-168, SOTA-tmpa8iuj, SOTA-tmpp1kra, SOTA-tmpu3f4z — Deferred/Proposed; cited as related work, its status noted where it bears -->
# LIT-tmpq1m62: Shampoo: Preconditioned Stochastic Tensor Optimization

Vineet Gupta, Tomer Koren and Yoram Singer (2018), Google Brain and
Princeton, [ARXIV-1802.09568](https://arxiv.org/abs/1802.09568), submitted 26 February 2018. Read at v2
(2 March 2018). It appeared at ICML 2018, and that version was not
compared. The origin of the Shampoo line the record holds through SOAP
([LIT-157](LIT-157.md)) and Distributed Shampoo ([LIT-158](LIT-158.md)).

## Key takeaways

- **The algorithm** (Algorithm 1, §1.1): for a weight matrix W ∈ R^(m×n),
  accumulate L_t = L_(t-1) + G_t G_tᵀ and R_t = R_(t-1) + G_tᵀ G_t from
  εI, and step W ← W − η L_t^(-1/4) G_t R_t^(-1/4). For an order-k tensor
  (Algorithm 2, §4.2) there is one n_i × n_i matrix per dimension, built by
  contracting the gradient with itself over every other dimension, applied
  at the power -1/2k. Memory is m² + n² instead of the m²n² of a full
  preconditioner, and root computation O(m³ + n³) instead of O(m³n³)
- **It is full-matrix AdaGrad, made affordable by a Kronecker factorization**
  (§1.2, Lemma 8). Shampoo builds directly on AdaGrad (Duchi, Hazan and
  Singer, 2011; not yet in the record): the sums are AdaGrad's accumulated
  second moments, kept per dimension rather than per coordinate or over the
  flattened vector. Lemma 8 is the whole argument: for gradients of rank at
  most r, (1/r)(εI + Σ g gᵀ) ≼ (εI + ΣGGᵀ)^(1/2) ⊗ (εI + ΣGᵀG)^(1/2). So
  the factored preconditioner upper-bounds full AdaGrad's in the PSD order,
  and its small eigenvalues "do not vanish". The -1/4 exponent comes out of
  that square root and the analysis (§1.1)
- **Regret O(√T)** (Theorems 7 and 10): √(2r) D Tr(L_T^(1/4)) Tr(R_T^(1/4))
  for matrices, in online convex optimization. The bound depends on the
  gradient rank r and on D = max‖W_t − W*‖_F, which the algorithm as stated
  does not bound, since the projection that would bound it is omitted as too
  expensive (§3). A diagonal variant (Appendix A) keeps only diag(GGᵀ) and
  diag(GᵀG) and has an analogous bound
- **What was actually run is not what was analysed** (§6). The
  preconditioners are updated once per batch of 128 with the averaged
  gradient. Their roots are recomputed every 20–100 steps, which "had almost
  no impact on accuracy". Momentum at α = 0.9 is added, which "slightly
  improved" convergence. Any dimension above about 1,200 falls back to the
  diagonal variant "with no apparent sacrifice in performance" (§5). None of
  the four heuristics is covered by the theorems, and none is measured.
  Every tensor is preconditioned separately, so the preconditioner is
  block-diagonal across the model (§5). Roots are taken by SVD
- **The experiments** (§6): CIFAR-10 on a 32-layer ResNet (2.4M parameters)
  and a 20-layer Inception (1.65M), CIFAR-100 on a 55-layer ResNet without
  batch norm (13.5M), and LM1B on a Transformer of 9.8M parameters. The
  baselines are SGD with momentum, Adam and AdaGrad, with ten learning rates
  between 0.01 and 10.0 swept per optimizer on CIFAR. On LM1B Shampoo ran at
  its default η = 1.0 while the others got "various" learning rates. Every
  comparison is a training-loss or test-perplexity curve (Figures 2–4).
  No final loss, accuracy or perplexity per optimizer is given in the text,
  and no run count or variance is reported
- **Step time** (Table 1, steps per second on a Tesla K40, batch 128):
  ResNet-32 2.151 against SGD's 2.184, Inception 3.506 against 3.638,
  ResNet-55 1.249 against 1.210, and LM1B 3.509 against SGD's 4.919 and
  Adam's 4.871. That last is 28.7% slower, at the only model with
  fully connected layers up to (2000, 256)

## Standing in the anthology

**Filed as the root of the Kronecker-factored preconditioner line, for its
algorithm and its theorem, not for its experiments.** [LIT-157](LIT-157.md)'s
equivalence and [LIT-158](LIT-158.md)'s overhead budget are both about this
algorithm grown up, and [SOTA-165](../practices.d/SOTA-165.md) is the class it founded. What this paper
contributes that they do not is the reason the factorization is safe: Lemma
8's PSD bound against full-matrix AdaGrad. It is also where the -1/4
exponent comes from, a quantity derived for the convex case and then carried
into deep learning.

**Measured against Adam, by curves only.** The paper runs Adam ([LIT-001](LIT-001.md))
beside SGD with momentum and AdaGrad on all four models, and shows Shampoo's
training loss or test perplexity below them. That is a comparison somebody
ran, so it is declared. It is a weak one: the models are 1.65M to 13.5M
parameters, the outcome is visible only in the plots, and on LM1B Shampoo's
learning rate was not tuned while the baselines' were. That asymmetry runs
against Shampoo, not for it.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Converging considerably
faster than commonly used optimizers" has no number anywhere in the body.
"Runtime per step is comparable" is true for the three convolutional models
and false for the language model, where Shampoo ran 28.7% fewer steps per
second. The body's sentence about Table 1 is "typically slower… by a small
margin" (§6), which that row does not fit. The convergence guarantee is convex and per-example. The
experiments are nonconvex, batched, momentum-augmented and use stale roots.
The paper says each of those things in its own text, and none of them
reaches the abstract.

**The underreported sentence is the stale-root one.** "Recomputed the roots
of the matrices once in every 20–100 steps. This had almost no impact on
accuracy" (§6) is the one line of the paper a practitioner most needs, and
it is asserted, not shown. [LIT-157](LIT-157.md) later reports the opposite at 360M–660M:
less frequent eigendecomposition degrades Shampoo, and worse the less often
it is done. The two are not in direct contradiction, since the scale, the
data and the exponent differ. But the 2018 claim is the unmeasured one.

**What it does not move.** [SOTA-001](../practices.d/SOTA-001.md) recommends Adam as the default, and
this paper's curves do not bear on it at any scale the record operates at.
[SOTA-168](../practices.d/SOTA-168.md)'s "Shampoo at the 1/2 power" is a variant that is not in this
paper, whose exponent is -1/4 per side for matrices. Read in full:
[NOTE-tmp640cm](../notes.d/NOTE-tmp640cm.md).

Shampoo extends AdaGrad ([LIT-tmp5q4ao](LIT-tmp5q4ao.md)): its Lemma 8 shows the Kronecker product of the two root factors bounds full-matrix AdaGrad's statistic, which AdaGrad's own paper proved bounds for but never ran.

Three of the heuristics §5 and §6 add without measuring are filed as practices: momentum, as a corroborating assertion beside K-FAC's ablation ([SOTA-tmpa8iuj](../practices.d/SOTA-tmpa8iuj.md)); recomputing the roots every 20–100 steps, contested by [LIT-157](LIT-157.md) and supported only by [LIT-158](LIT-158.md)'s later measurement ([SOTA-tmpu3f4z](../practices.d/SOTA-tmpu3f4z.md)); and the diagonal fallback above about 1,200 per dimension, held at `Deferred` ([SOTA-tmpp1kra](../practices.d/SOTA-tmpp1kra.md)).
