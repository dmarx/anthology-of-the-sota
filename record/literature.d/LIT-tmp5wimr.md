---
status: Active
title: 'Optimizing Neural Networks with Kronecker-factored Approximate Curvature'
version: 1
tags:
- training-optimization
- model-stability
date: '2026-12-09'
published: '2015-03-19'
arxiv: '1503.05671'
first_author: 'Martens'
keywords:
- 'k-fac'
- 'natural-gradient'
- 'fisher-information'
- 'kronecker-factorization'
- 'second-order-optimization'
- 'damping'
- 'levenberg-marquardt'
- 'block-tridiagonal'
- 'centering-and-whitening'
- 'deep-autoencoders'
implementations:
- 'cs.toronto.edu/~jmartens/docs/KFAC3-MATLAB.zip'
summary: >-
  Martens and Grosse (2015), [ARXIV-1503.05671](https://arxiv.org/abs/1503.05671). Approximates each layer's
  block of the Fisher as the Kronecker product of an activation covariance
  and a sampled-gradient covariance, so the inverse costs two small
  inverses per layer. Wrapped in Levenberg-Marquardt damping, a rescaling
  by the exact Fisher and a solved-for momentum. The evidence is three deep
  autoencoders (MNIST, CURVES, FACES), training error only, one GPU, against
  Nesterov SGD, one curve per arm with no repeats or variance reported. With momentum and a
  batch that grows to the full training set by iteration 500, K-FAC is
  "much faster" in wall-clock (figures, no numbers). Without its momentum
  it "wasn't significantly faster than the baseline".
extended_by:
- LIT-Dangel-2025-768
---
<!-- inactive-ok-file: SOTA-tmp2ijan, SOTA-tmp9ivel, SOTA-tmp9twpv, SOTA-tmpa8iuj, SOTA-tmpu3f4z — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmp5wimr: Optimizing Neural Networks with Kronecker-factored Approximate Curvature

Martens and Grosse (2015), [ARXIV-1503.05671](https://arxiv.org/abs/1503.05671), submitted 19 March 2015,
read at v7 (8 June 2020). ICML 2015. MATLAB code from the first author's
page. The origin of K-FAC.

## Key takeaways

- **The approximation** (§3). The Fisher block for layers i and j is
  E[ā ā^T ⊗ g g^T]. K-FAC replaces it with E[ā ā^T] ⊗ E[g g^T], which
  assumes activation products are independent of gradient products. The
  paper says this "likely won't become exact under any realistic set of
  assumptions". Its error is bounded by third- and fourth-order cumulants,
  so it is small where the joint distribution is near Gaussian. On one
  network (256-20-20-20-20-20-10, tanh, 16×16 MNIST) the summed error over
  the middle four layers is 2894.4 against a bound of 4134.6. The authors
  know of no argument why the Gaussian condition should hold
- **Two inverse structures** (§4). Block-diagonal, one block per layer:
  invert two matrices per layer and apply as G⁻¹ V Ā⁻¹. Block-tridiagonal:
  model the gradient as a chain-structured Gaussian graphical model across
  layers. The case for both is that the *inverse* Fisher is near
  block-tridiagonal even though the Fisher is not, shown by images of one
  small network (Figures 3, 5, 6)
- **The true Fisher, by sampling** (§5). G is computed from one extra
  backward pass with targets sampled from the model's own predictive
  distribution, not from the training labels. The empirical Fisher is
  rejected in a footnote, on the authority of earlier work, and not
  measured here. Factors are running averages with decay
  min(1 − 1/k, 0.95)
- **Damping is most of the algorithm** (§6). Tikhonov damping is added to
  each Kronecker factor separately, weighted by the ratio of their mean
  eigenvalues (π_i). The step is then rescaled by minimizing the quadratic
  model under the exact Fisher on the mini-batch. λ follows a
  Levenberg-Marquardt rule, and the factor damping γ has its own greedy
  search every 20 iterations. Figure 7, at one iterate of the MNIST
  autoencoder, shows the unrescaled step barely improves the objective
  at any damping strength. The factored damping "often works better than
  the exact version", for reasons "still somewhat mysterious to us"
- **Momentum by a two-dimensional solve** (§7): step = αΔ + μδ₀, with
  α and μ chosen to minimize the quadratic model. On a noiseless quadratic
  this is preconditioned conjugate gradient
- **Cost** (§8, counted, not timed). At the paper's settings the
  per-iteration cost is (3.425C₁ + 1.25C₂)ℓd²m plus inverse terms of
  order 0.055ℓd³, against (2C₁ + C₂)ℓd²m for SGD at the same batch.
  The inverses are recomputed every 20 iterations, the factor statistics
  on 1/8 of the batch, the exact-Fisher products on 1/4 of it
- **Invariance** (§10, Theorem 1). Without damping or momentum, K-FAC's
  path is invariant to invertible affine transforms of each layer's
  activities and pre-activations. That includes logistic versus tanh and
  any affine input preprocessing. Corollary 3: block-diagonal K-FAC is
  gradient descent on a network whose activities and backpropagated
  gradients are centered and whitened under the model's distribution
- **The experiments** (§13): the three deep autoencoders of Hinton and
  Salakhutdinov (2006), ℓ2 at 10⁻⁵, training reconstruction error, a GTX
  580 in MATLAB. Baseline: Nesterov SGD set by Sutskever et al. (2013)'s
  prescription, batch 250 or 500 chosen from "a small range of
  candidates". K-FAC uses a batch that grows exponentially from 1,000 to
  the whole training set at iteration 500. Both report the lower of the
  current and the Polyak-averaged iterate. The result is read off log-scale
  figures: per-iteration progress "orders of magnitude" higher and
  per-second progress "much higher" than the baseline
- **Batch scaling** (Figure 9, MNIST only, batch 2,000 to 6,000).
  K-FAC's per-iteration progress grows superlinearly in batch size, the
  baseline's barely. Without momentum K-FAC's growth is linear or
  sublinear. The paper reads this as gradient noise being K-FAC's limit
- **Ablations that exist**: momentum (without it, not significantly
  faster than the baseline), rescaling (Figure 7, one iterate), and
  block-tridiagonal against block-diagonal (25–40% more progress per
  iteration, "only moderately" more per second, so the authors call
  block-diagonal "probably the better option")

## Standing in the anthology

**Filed as the origin of a method the record already uses and teaches,
and had not held.** [LIT-768](LIT-768.md) is a tutorial on this paper's approximation,
[LIT-746](LIT-746.md) ships it as a linear operator, and [LIT-401](LIT-401.md) computes influence at
52B with its eigenvalue-corrected successor. Before this note none of
them had the original to point at. It is the oldest member of the
matrix-preconditioner class [SOTA-165](../practices.d/SOTA-165.md) recommends: Shampoo, filed alongside
this one, and SOAP ([LIT-157](LIT-157.md)) came after it. Its factors are not
theirs. K-FAC's come from the layer's input activations and sampled
output gradients, Shampoo's from the gradient matrix itself.

**What it does not move** ([DP-010](../../docs/design-principles.md#dp-10)). It does not bear on [SOTA-001](../practices.d/SOTA-001.md) or on
[SOTA-165](../practices.d/SOTA-165.md)'s comparison with AdamW. Adam was posted three months earlier,
and the baseline here is Nesterov SGD, on fully-connected autoencoders,
measured by training error. The paper's support for [SOTA-165](../practices.d/SOTA-165.md)'s class is
historical, not comparative. The paper has none of the tuning
[SOTA-165](../practices.d/SOTA-165.md)'s source ([LIT-156](LIT-156.md)) says such comparisons need. The baseline's
batch was picked from a few candidates, and K-FAC got a batch schedule
designed for it.

**What the abstract and conclusion say that the body does not.** The
abstract credits K-FAC with working "very well in highly stochastic
optimization regimes". The experiments that show it beating SGD drive the
batch to the full training set by iteration 500. The body names gradient
noise as K-FAC's main limit and the growing batch as the fix. The
conclusion calls K-FAC "virtually free from the need for hyper-parameter
tuning". §6.5 says the initial λ and its decay "may be application
dependent, and setting them inappropriately could significantly slow down
K-FAC". The conclusion also calls it "ideally suited for a massively
distributed implementation", which no experiment touches. §11 says each
added element is "important", and the paper shows ablations for three:
momentum, rescaling and the tridiagonal inverse.

**The hedge on the approximation travels less than the approximation.**
§3 says the Kronecker factorization will not become exact under realistic
assumptions. The record's tutorial [LIT-768](LIT-768.md) gives the cases where it is
exact, which are a single data point and a deep linear network. Both
statements are true, and the second is about test oracles, not about
networks anyone trains.

Read in full: [NOTE-tmp0a775](../notes.d/NOTE-tmp0a775.md).

Five practices take an instruction from it: [SOTA-tmp2ijan](../practices.d/SOTA-tmp2ijan.md) the rescaling under the exact Fisher that Figure 7 shows at one iterate, [SOTA-tmpa8iuj](../practices.d/SOTA-tmpa8iuj.md) the momentum without which K-FAC was not faster than Nesterov SGD, and three held at `Deferred` or contested because the paper asserts them without a figure — the factored damping ([SOTA-tmp9twpv](../practices.d/SOTA-tmp9twpv.md)), the sampled rather than empirical Fisher ([SOTA-tmp9ivel](../practices.d/SOTA-tmp9ivel.md)), and recomputing the inverses every 20 iterations ([SOTA-tmpu3f4z](../practices.d/SOTA-tmpu3f4z.md)).
