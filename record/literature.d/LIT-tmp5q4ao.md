---
status: 'Active'
title: 'Adaptive Subgradient Methods for Online Learning and Stochastic Optimization'
version: 1
tags:
- training-optimization
- analysis-and-evaluation
date: '2026-12-09'
published: '2011-07-01'
# Published in JMLR 12 (2011) 2121-2159 and never posted to arXiv; JMLR
# assigns no DOI, so the source is the journal's page (ADR-009). The header
# gives month and year only ("Published 7/11"), hence the first of the month.
# A preliminary version appeared at COLT 2010.
url: 'https://jmlr.org/papers/v12/duchi11a.html'
first_author: 'Duchi'
keywords:
- 'subgradient-methods'
- 'adaptivity'
- 'online-learning'
- 'stochastic-convex-optimization'
- 'adagrad'
- 'regret-bounds'
- 'proximal-functions'
- 'regularized-dual-averaging'
- 'composite-mirror-descent'
- 'l1-regularization'
- 'full-matrix-preconditioning'
implementations: []
summary: >-
  Duchi, Hazan and Singer (2011), JMLR. AdaGrad: per-coordinate steps scaled
  by the root of each coordinate's accumulated squared gradients, with regret
  bounds for online convex optimization that compete with the best diagonal
  (or full-matrix) proximal term in hindsight, up to a factor set by the
  domain's geometry. All experiments are linear models trained in one online
  pass, one example per step. On RCV1 test error is 0.044 against RDA's 0.051
  (ECAT). On MNIST, Passive-Aggressive beats it, 0.062 against 0.066. The
  full-matrix version is analysed and never run. No neural network appears.
extended_by:
- LIT-Kingma-2014-001
- LIT-tmpq1m62
---
<!-- inactive-ok-file: SOTA-tmp17tv3, SOTA-tmpbo2xe, SOTA-tmpxfh72 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmp5q4ao: Adaptive Subgradient Methods for Online Learning and Stochastic Optimization

Duchi, Hazan and Singer (2011), Journal of Machine Learning Research 12,
2121–2159, [jmlr.org/papers/v12/duchi11a.html](https://jmlr.org/papers/v12/duchi11a.html).
Submitted March 2010, published July 2011. A preliminary version appeared at
COLT 2010. The paper that named AdaGrad.

## Key takeaways

- **The algorithm** (§1.1, §3, Figure 1): keep, for each coordinate i, the
  norm of that coordinate's gradient history, s_t,i = ‖g_1:t,i‖₂, and use
  H_t = δI + diag(s_t) as the proximal matrix in either regularized dual
  averaging or composite mirror descent. With no regularizer and no
  constraint this is the familiar update x_t+1 = x_t − η g_t / (δ + √Σ g²).
  Frequent features get small steps and rare ones large steps. δ sits
  outside the square root, and the paper says that "in practice δ can be set
  to 0" (§1.1), although the dual-averaging bound needs δ ≥ max_t ‖g_t‖∞
  (Theorem 5)
- **The guarantee** (Theorem 5, Corollaries 1 and 6): regret
  O(D∞ Σ_i ‖g_1:T,i‖₂), which is √d times the best regret over diagonal
  proximal matrices with trace at most d, chosen in hindsight. On sparse
  heavy-tailed features (feature i present with probability ∝ i^−α) the
  bound is O(max{log d, d^(1−α/2)} √T) against O(√(dT)) for online gradient
  descent (§1.3). That is a comparison of upper bounds, not of losses
- **"As good as the best proximal function in hindsight" holds up to the
  domain.** §3 cites McMahan and Streeter for the precise statement: within
  a factor of √2·R/r of the best diagonal matrix, where R and r are the radii
  of ℓ∞ balls containing and contained in the domain. For an ℓp ball,
  R/r = d^(1/p), so √d for the ℓ2 ball
- **The proof rests on the proximal term never shrinking.** §2 assumes
  ψ_t+1 ≥ ψ_t, and the bound telescopes because s_t only grows (Eq. 14).
  An accumulator that forgets, as an exponential average does, breaks
  exactly that step. That is the defect [LIT-018](LIT-018.md) later found in Adam's proof
- **Full-matrix AdaGrad** (§4, Theorem 7, Corollary 11): H_t = δI + G_t^½
  with G_t = Σ g gᵀ, regret O(‖x*‖₂ tr(G_T^½)), lower than diagonal when
  some rotation makes the gradients sparse. The paper calls it
  "computationally impractical in high dimensions" (§1.1) and "likely to be
  confined to a few thousand dimensions" (§5). It is not run: "It remains to
  be tested whether using the full outer product matrix can further improve
  performance" (§7)
- **Block-diagonal as the middle ground** (§7, Corollary 12): full-matrix
  statistics within blocks of coordinates, diagonal across them, with the
  same form of bound. Proposed and analysed, not run
- **Experiments** (§6): linear models only, fully online, one example per
  step, one pass. RCV1 (about 800,000 documents, about 2M bigram features,
  binary hinge loss with ℓ1, averaged over four 75/25 splits): test error
  0.044, 0.053, 0.040 and 0.035/0.034 for ECAT, CCAT, GCAT and MCAT,
  against RDA's 0.051, 0.064, 0.046, 0.037 and AROW's 0.049, 0.061, 0.044,
  0.039 (Table 1). ImageNet ranking (15,000 per-class linear rankers on
  10,000-dimensional sparse visterms, 100,000 steps each): average precision
  0.6022 against AROW's 0.5813 and RDA's 0.5042, but AROW is ahead on
  precision at 1, 3, 5 and 10 (0.8597 against 0.8502 at 1; Table 2)
- **Where it does not win.** MNIST through 30,000 Gaussian-kernel features:
  unregularized test error 0.066 against Passive-Aggressive's 0.062, though
  well ahead of RDA's 0.108 (Table 3). Census income (4,001 binary
  features, ten shuffles): AROW beats it at every training fraction, 0.044
  against 0.047 on the full set (Table 4). PA is non-adaptive, so the MNIST
  row is a counterexample to the abstract's sentence
- **Variance is asserted, not shown**: "on the order of 10⁻⁵" for ImageNet
  and 10⁻⁶ for census and the sparsity sweep, so no error bars are drawn
- **ℓ1 sparsity comes cheap** (§5.1, Tables 1, 3, 4, Figure 7): adaptive RDA
  gives sparser and more accurate predictors than RDA, and on RCV1 matches
  AROW once more than about 1% of weights are non-zero. Adaptive FOBOS is
  the exception: less sparse than FOBOS on RCV1 (0.238 against 0.194
  non-zero on ECAT)

## Standing in the anthology

**Filed as the origin of per-coordinate adaptive step sizes, and as a paper
about convex online learning.** Adam ([LIT-001](LIT-001.md)) took its per-parameter scaling
from here and replaced the sum with an exponential average. The record's
note on Distributed Shampoo ([LIT-158](LIT-158.md)) describes Shampoo as a
Kronecker-factored approximation to the full-matrix algorithm of §4, which
this paper analyses and never runs.
Read in full: [NOTE-tmpeya9i](../notes.d/NOTE-tmpeya9i.md).

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Significantly simplifies setting a
learning rate" is a property of the bound: the stepsize that minimizes it is
D∞/√2, which needs the domain's ℓ∞ diameter. The experiments still tune it.
ImageNet cross-validates "the choice of initial stepsize for each algorithm"
(§6.2), and no experiment varies the stepsize to show lower sensitivity.
"Outperform state-of-the-art, yet non-adaptive, subgradient algorithms"
holds against RDA and FOBOS everywhere. Against Passive-Aggressive it fails
on MNIST, where the text calls the two "similar". The conclusion's careful
version groups AdaGrad with AROW, which is adaptive and wins the census task
and the top-k ImageNet columns.

**What it does not bear on.** Every result is convex, linear and one example
at a time. Nothing here tests per-coordinate scaling on a neural network,
at a minibatch, or against momentum SGD. The claims the record makes about
adaptive optimizers on deep networks, from Adam's default to their
generalization, have to rest on other papers.

Three practices are filed from its experiments and analysis, all from linear models trained one example at a time: [SOTA-tmpxfh72](../practices.d/SOTA-tmpxfh72.md) takes the per-coordinate step from its comparisons with RDA and FOBOS on four tasks, [SOTA-tmp17tv3](../practices.d/SOTA-tmp17tv3.md) takes Table 1's finding that adaptive dual averaging with ℓ1 matched adaptive FOBOS's error with about a third of the non-zero weights, and [SOTA-tmpbo2xe](../practices.d/SOTA-tmpbo2xe.md) holds its unmeasured advice on δ for the mirror-descent form, where its dual-averaging bound asks for the opposite.
