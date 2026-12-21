---
number: 451
status: Read
formerly:
- NOTE-tmp0a775
paper: LIT-895
title: 'Optimizing Neural Networks with Kronecker-factored Approximate Curvature'
version: 1
date: '2026-12-09'
summary: >-
  Each layer's Fisher block becomes activation covariance ⊗ sampled-gradient
  covariance, inverted per factor and wrapped in damping that rescales by
  the exact Fisher. Three deep autoencoders against Nesterov SGD, training
  error, one GPU, no repeats reported, results only in figures. With its momentum
  and a batch grown to the full set by iteration 500 it is much faster;
  without the momentum it is not significantly faster. The approximation's
  quality is shown on one 20-unit-wide tanh network. Read in full at
  arXiv v7, appendix included.
---

<!-- pattern-ok-file: retired-citations SOTA-286, SOTA-439, THEORY-045 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-451: Optimizing Neural Networks with Kronecker-factored Approximate Curvature

Read in full from the arXiv v7 PDF (8 June 2020) as extracted text:
fourteen sections, references and Appendices A–D (the cumulant
derivation, inverting sums of Kronecker products, the cheap v^T F v
trick, and the invariance proofs). The ICML 2015 version was not
compared with v7. The images in Figures 2, 3, 5 and 6 and the curves in
Figures 7, 9, 10 and 11 were not inspected beyond the axis labels and
legends that survived extraction. Every result in §13 is a curve. The
text gives no final error, time-to-target or speed-up ratio for any
benchmark.

## Contribution

A non-diagonal, non-low-rank approximation to the inverse Fisher whose
cost does not grow with the data used to estimate it. That combination is
what lets curvature statistics be averaged over many mini-batches, which
Hessian-free optimization could not do. Around it, a complete optimizer:
damping in two stages, a momentum solved for at each step, and cost cuts
that bring an iteration to a few gradient passes. Heskes (2000) had the
block-diagonal Kronecker approximation. What is new here is the
tridiagonal inverse, the sampled Fisher, online estimation, the damping
and the momentum.

## Key insight

**Approximate the inverse, not the matrix.** A layer's Fisher block
factors (approximately) into an input side and an output side, and the
Kronecker product inverts factor by factor. Across layers the Fisher is
dense, but its inverse is close to block-tridiagonal. A layer's gradient
is best predicted by its neighbours' gradients, so the precision matrix
is near-sparse where the covariance is not. The second half of the paper
then says the approximation alone is not enough. A step from it is
"a very poor update" unless it is rescaled by a quadratic model under
the exact Fisher (§6.4, Figure 7).

## Assumptions

- Fully-connected feed-forward networks with element-wise nonlinearities,
  biases folded in as a homogeneous coordinate (§2.1). Convolutions and
  recurrence are named as future work (§14)
- The loss is a negative log-likelihood of an exponential-family output
  with z the natural parameters, so that the Fisher equals the
  generalized Gauss-Newton matrix (§2.2). Least squares and cross-entropy
  qualify
- The Fisher expectation over y is under the model's predictive
  distribution, estimated with one sampled target per case. Lemma 4, and so
  the cumulant analysis of §3.1, fails for the empirical Fisher (footnote
  3)
- The Kronecker step assumes products of activations are independent of
  products of output gradients (eq. 2). The error is small insofar as the
  joint distribution of each four-tuple is near Gaussian, and the authors
  know of no reason it should be
- Invariance (Theorem 1, Corollary 2) assumes damping absent or negligible,
  no momentum, and fixed transforms. With transforms that vary smoothly with
  θ, such as batch statistics, it holds only approximately, and exactly as
  the step goes to zero
- Experimental setting: three autoencoders with layers up to 2,000 units,
  batch sizes from 250 to the full training set, a single GTX 580. Nothing
  here is a transformer, a language model or a held-out metric

## Key results

- **Approximation error** (§3.1, Figure 2): on a 256-20-20-20-20-20-10
  tanh network after 7 batch-mode K-FAC iterations on 16×16 MNIST, the
  summed absolute error of the Kronecker step over the middle 4 layers is
  2894.4, against the cumulant bound's 4134.6. One network, one
  iterate
- **Inverse structure** (§4.4, Figures 3, 5, 6): on the same network the
  inverse of the factored Fisher is approximately block-tridiagonal, and
  the tridiagonal approximation fits the inverse better than the
  block-diagonal one. The evidence is images only
- **Rescaling** (§6.4, Figure 7): at iteration 500 of block-tridiagonal
  K-FAC on the MNIST autoencoder, the one-step improvement in h is plotted
  against damping strength γ from 10⁻⁷ to 10¹. Unrescaled Δ improves the
  objective only at very large γ. Rescaled Δ allows small γ and a larger
  improvement. One iterate of one problem
- **Batch size** (§13, Figure 9, MNIST, m = 2,000, 4,000, 6,000):
  K-FAC's per-iteration progress is "a superlinear function of m". Without
  momentum it is "linear or slightly sublinear". The baseline gains much
  less from larger m. Read from curves
- **Main comparison** (§13, Figures 10 and 11, CURVES, MNIST, FACES):
  block-tridiagonal and block-diagonal K-FAC, with the exponential batch
  schedule and momentum, against Nesterov SGD at m = 250 (CURVES) and 500
  (MNIST, FACES). K-FAC shows "orders of magnitude" more progress per
  iteration and "much higher" per second. Time axes run to about 7,000 s,
  9,000 s and 14,000 s. The figures give no numbers, no seeds and no
  error bars. Momentum-free K-FAC "wasn't significantly faster than the
  baseline"
- **Tridiagonal against diagonal** (§13): 25–40% more progress per
  iteration, "only moderately" more per second. On FACES the SVDs of
  2,000 × 2,000 factors account for much of the extra per-iteration cost
- **Cost** (§8): per-iteration serial cost at the experimental settings,
  block-diagonal, is (3.425C₁ + 1.25C₂)ℓd²m + 0.055C₃ℓd³ +
  1.1C₅ℓd²·min(d, m). SGD's is (2C₁ + C₂)ℓd²m. The constants are
  not measured, and inverses "tend to be... harder to parallelize on
  modern GPU architectures (indeed, CPU implementations are often
  faster)"

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The Kronecker factorization captures the "coarse structure" of the Fisher | weak | Figure 2 and two error totals, on one 20-unit-wide tanh network at one iterate |
| C2 | The inverse Fisher is approximately block-tridiagonal and the Fisher is not | weak | Figures 3, 5, 6 on the same network, by eye. The graphical-model argument in §4.1 is a motivation, not a proof |
| C3 | K-FAC's update is invariant to affine reparameterizations of each layer, including sigmoid versus tanh and input preprocessing | strong, under its conditions | Theorem 1 with proof in Appendix D. Requires no damping and no momentum, so it does not describe the algorithm as run |
| C4 | Block-diagonal K-FAC is gradient descent on a centered and whitened network | strong | Corollary 3, proved |
| C5 | Rescaling by the exact Fisher is needed for good steps | moderate | Figure 7, one iterate of one problem, γ swept over eight decades |
| C6 | With its momentum and a growing batch, K-FAC beats tuned Nesterov SGD in wall-clock on the deep-autoencoder benchmarks | moderate | Figures 10, 11: three problems, one curve per arm and no repeats reported, training error, curves without numbers. The baseline batch came from a small candidate set. The arms differ in batch policy as well as optimizer |
| C7 | K-FAC's advantage depends on its momentum | moderate | §13: without it, "not significantly faster" on all three problems |
| C8 | K-FAC works very well in highly stochastic regimes | weak | Abstract. The winning runs reach full batch by iteration 500. Figure 9 says gradient noise is K-FAC's main limit |
| C9 | The sampled (true) Fisher works better than the empirical Fisher | unsupported here | Footnote 3 and §11 defer to Martens (2010, 2014) and "our experience". No comparison is run |
| C10 | The factored damping often beats the exact Tikhonov version | weak | §6.3: stated, no figure, reasons "still somewhat mysterious" |
| C11 | K-FAC is virtually free of hyperparameter tuning | weak | Conclusion. §6.5 says the initial λ and its decay rate may need setting per application and can "significantly slow down K-FAC" |
| C12 | K-FAC is well suited to massively distributed training | unsupported | §13 and §14: inferred from fewer iterations. No distributed run |

## Method

Per layer i, keep running averages of Ā = E[ā ā^T] (input
activations with a bias coordinate) and G = E[g g^T] (pre-activation
gradients from a backward pass with sampled targets). Every T₃ = 20
iterations, invert the damped factors (Ā + π√γ I) and (G + √γ/π I),
with π² the ratio of mean eigenvalues. For the tridiagonal variant, also
form the cross-layer regression terms Ψ and conditional covariances and
invert those through the SVD route of Appendix B. Each iteration:

1. Compute the gradient on the batch, and the factor statistics on a
   random 1/8 of it
2. Form Δ = −F̃⁻¹∇h with the current inverses (G⁻¹ ∇W Ā⁻¹ per
   layer in the block-diagonal case)
3. Solve the 2×2 system for α and μ that minimizes the quadratic model
   with the exact Fisher plus (λ + η)I on a random 1/4 of the batch,
   using two forward-mode Jacobian products (Appendix C)
4. Step δ = αΔ + μδ_prev
5. Every T₁ = 5 iterations, update λ by the reduction ratio ρ
   (×(19/20)⁵ if ρ > 3/4, ÷ if ρ < 1/4). Every T₂ = 20, try γ, ω₂γ and
   γ/ω₂ and keep the one with the lowest model value

λ starts at 150. Decay for the statistics is min(1 − 1/k, 0.95).

## Concepts

- **Fisher (true Fisher)**: E[Dθ Dθ^T] with y drawn from the model's
  predictive distribution. For exponential-family outputs it equals the
  GGN
- **Empirical Fisher**: the same with y from the training labels. The
  paper does not use it and calls it a poor choice
- **Khatri-Rao form**: the whole matrix of Kronecker blocks Āᵢ₋₁,ⱼ₋₁ ⊗
  Gᵢ,ⱼ before any block structure is imposed. There is no known
  efficient inverse for it
- **Factored Tikhonov damping**: damping added to each Kronecker factor
  rather than to their product, so the damped block stays one Kronecker
  product
- **Re-scaling**: choosing the step length (and momentum) by the
  quadratic model under the exact mini-batch Fisher. The paper notes this
  makes K-FAC Hessian-free with K-FAC as preconditioner and one CG step

## Connections

The direct ancestors are Hessian-free optimization (Martens, 2010), the
natural-gradient analysis of Martens (2014), Heskes (2000) for the
block-diagonal Kronecker form, TONGA and Ollivier (2013) for per-unit
blocks, and Grosse and Salakhutdinov's FANG (2015) for the graphical-model
view. Povey et al. (2015) developed a concurrent Kronecker method with the
empirical Fisher. None of these is in the record. The baseline is
Sutskever et al. (2013), not in the record either. In the record, [LIT-768](../literature.d/LIT-768.md)
teaches this approximation and extends it to the GGN and empirical Fisher
under both flattening conventions. [LIT-746](../literature.d/LIT-746.md) implements it, and [LIT-401](../literature.d/LIT-401.md) uses
its eigenvalue-corrected descendant. Shampoo (arXiv 1802.09568, filed
alongside this note) and SOAP ([LIT-157](../literature.d/LIT-157.md)) are later Kronecker
preconditioners built from the gradient rather than from activations and
backpropagated outputs.

## Recommendations

- **R1**: When preconditioning with a Kronecker-factored curvature, do
  not use the raw step. Rescale it with a quadratic model under a more
  exact curvature, or by some line search. *Topic:* training-optimization.
  *Status:* experimental. *Strength:* moderate (C5), one iterate of one
  problem
- **R2**: Damp each Kronecker factor separately, scaled by the ratio of
  the factors' mean eigenvalues, and adapt that damping apart from the
  trust-region λ. *Strength:* weak (C10)
- **R3**: Estimate the output-gradient factor with targets sampled from
  the model, not with the training labels. *Strength:* unsupported by this
  paper (C9). [LIT-768](../literature.d/LIT-768.md) shows the two give different matrices, and neither
  paper compares them in training
- **R4**: Refresh the factor inverses every few tens of steps rather than
  every step. *Strength:* weak. §8 reports "only a modest decrease in the
  quality of the updates" and shows no figure
- **R5**: Pair a curvature preconditioner with a growing batch, because
  its per-iteration gain grows with batch size and gradient noise is its
  limit. *Strength:* weak (Figure 9, one problem, m up to 6,000)

## Bearing on the record

**Four documents say a paper tested K-FAC when it did not.** [LIT-476](../literature.d/LIT-476.md),
its reading [NOTE-225](NOTE-225.md), and [SOTA-286](../practices.d/SOTA-286.md) all list K-FAC with Adam's second
moment and HesScale as preconditioners for the local-volume estimator that
"all work well and similarly". [LIT-768](../literature.d/LIT-768.md) repeats the claim in its standing.
The local-volume paper (arXiv 2501.18812, checked at v1 and v2) tests naïve, full
Hessian, diag(H), HesScale and Adam's first and second moments. It cites
this paper once, for the relation between the loss Hessian and the
Fisher (§5.4). No K-FAC result exists there to be cited. The error
matters beyond itself. The local-volume finding is that axis-aligned
preconditioners work and the full Fisher does not, and K-FAC is neither
axis-aligned nor full. Listing it among the winners erases the distinction
the finding rests on. It is evidence about nothing in this paper, and it
should come out of all four documents.

**[LIT-768](../literature.d/LIT-768.md) cites this paper's approximation correctly, with one missing
line.** Its account of the factorization, the sampled Fisher with one
sample, the restriction to fully-connected layers and the warning
against the empirical Fisher matches §3, §5 and footnote 3. Its sentence
"nothing here measures whether KFAC trains faster than anything" is true
of the tutorial. The measurement now in the record is this paper's
autoencoder comparison, and [LIT-768](../literature.d/LIT-768.md)'s standing could say so. Its exact
cases do not contradict §3's statement that the factorization will not be
exact "under any realistic set of assumptions". They are test oracles,
and [SOTA-439](../practices.d/SOTA-439.md) already says the tests cannot exercise a varying
nonlinearity. This paper's Figure 2 measures exactly that case, on one
small tanh network.

**[SOTA-439](../practices.d/SOTA-439.md) is not moved.** It tests factor computation, and this paper
proposes no such test. It sources nothing there.

**[SOTA-165](../practices.d/SOTA-165.md) gains its oldest member and no evidence.** K-FAC fits its
title, a matrix rather than entrywise preconditioner, but this paper
compares against Nesterov SGD, not AdamW, on 2006 autoencoders. It is also
an example of the unequal-tuning pattern [SOTA-165](../practices.d/SOTA-165.md)'s source [LIT-156](../literature.d/LIT-156.md)
describes. The baseline's batch was chosen from a few candidates, while
K-FAC got a batch schedule built around its own noise sensitivity, so
the arms differ in more than the optimizer. [SOTA-001](../practices.d/SOTA-001.md) is not moved either.

**[SOTA-221](../practices.d/SOTA-221.md) gets one early, weak instance.** Its claim is that past the
batch where an optimizer stalls, the fix is the optimizer's conditioning.
Figure 9 shows a curvature-preconditioned optimizer turning batch size
into per-iteration progress superlinearly while Nesterov SGD barely
gains. It is one autoencoder, training error, batches of 2,000 to 6,000
and curves only. That is consistent with [SOTA-221](../practices.d/SOTA-221.md) and too thin to source
it. [NOTE-144](NOTE-144.md)'s remark that "other optimizers (KFAC) may extend" the
perfect-scaling regime points to the same figure.

**[THEORY-045](../theory.d/THEORY-045.md) stands as written.** Its sentence that "axis-aligned
approximations" of the Fisher do better is what the local-volume paper
tested. The wrong K-FAC line is in the documents above, not in the
theory. The idea it quotes from §3.3 of that paper, that adaptive
optimizers approximate natural gradient, gets no evidence from here. This
paper approximates natural gradient on purpose and measures training
error only.

## Limitations

- No repeat runs, seeds or error bars are reported anywhere, and the
  text gives no number for any comparison
- Training error only, by design ("chiefly interested in optimization
  speed"), on 2006 autoencoder benchmarks. Generalization is never
  measured
- The reported error is the lower of the raw and the Polyak-averaged
  iterate, chosen per point
- The main comparison changes optimizer and batch policy together. K-FAC
  with a fixed batch appears only without momentum, which is not the
  configuration that wins
- The cost model is counted, not timed, and its constants are not given.
  The implementation ran its tasks serially in MATLAB on one GTX 580
- Approximation quality rests on one network with 20-unit hidden layers.
  The experiments use layers up to 2,000 units, where it is not checked
- Four elements called "important" in §11 have no ablation: online
  estimation, adaptive γ, the sampled Fisher and the factored damping.
  The γ adaptation is said to matter because good values "change
  significantly over the course of optimization", and no figure shows it
- Of this note: no figure was inspected beyond its extracted labels, and
  the ICML version was not compared with v7

## Open questions

- Does the advantage survive a fixed-batch comparison with momentum, or a
  baseline given the same growing batch?
- How good is the Kronecker step at the layer widths the experiments
  use, and in networks with attention or normalization, which the paper
  does not cover?
- What does the sampled-versus-empirical Fisher choice cost in training?
  The paper asserts an answer and [LIT-768](../literature.d/LIT-768.md) shows the matrices differ, but
  neither runs the comparison
- Is the factored damping better than exact Tikhonov, and why? §6.3
  leaves it "somewhat mysterious"
