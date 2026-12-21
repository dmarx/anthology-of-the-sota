---
number: 467
status: Read
formerly:
- NOTE-tmp640cm
paper: LIT-924
title: 'Shampoo: Preconditioned Stochastic Tensor Optimization'
version: 1
date: '2026-12-09'
summary: >-
  One accumulated second-moment matrix per tensor dimension, applied at the
  power -1/2k (-1/4 per side for a matrix). Their Kronecker product
  dominates full-matrix AdaGrad's in the PSD order, which yields an O(√T)
  convex regret bound. The experiments run a different algorithm (batched,
  with momentum, roots refreshed every 20–100 steps, diagonal above about
  1,200) on four models of 1.65M–13.5M parameters, one run each, shown only
  as curves. Read in full at arXiv v2, appendices included.
---

<!-- pattern-ok-file: retired-citations SOTA-144, SOTA-168, SOTA-275, SOTA-276, THEORY-024 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-467: Shampoo: Preconditioned Stochastic Tensor Optimization

Read in full from the arXiv v2 PDF (2 March 2018) as extracted text: six
sections, references and Appendices A–C (the diagonal variant, the tensor
proofs, two lemma proofs). The ICML 2018 version was not compared. Figures
2, 3 and 4 hold every optimizer comparison the paper makes, and their
curves were not readable from the extraction. Only the axes and legends
survived. So every convergence comparison below is the paper's description
of a plot. Table 1 survived and is recorded exactly.

## Contribution

A full-matrix preconditioner that fits in memory, with a proof that it is
not a worse one. Before it, the choices were full-matrix AdaGrad, which
costs (mn)² memory for an m × n layer, or a diagonal approximation that
throws away every correlation between coordinates. K-FAC had factored the
preconditioner per layer, but by modelling the network's Fisher matrix,
which ties it to the architecture. Shampoo factors per tensor dimension from
the gradient alone, so any tensor of any order can be preconditioned
knowing only its shape, and it comes with a regret bound.

## Key insight

**A gradient matrix's row covariance and column covariance, multiplied
together, cover its full covariance.** For gradients of rank at most r,
Lemma 8 gives (1/r)(εI + Σ g gᵀ) ≼ (εI + ΣGGᵀ)^(1/2) ⊗ (εI + ΣGᵀG)^(1/2).
The left side is full-matrix AdaGrad's statistic and the right is the
Kronecker product of two small matrices. Because the factored side is the
larger one, the small eigenvalues that do the useful preconditioning are not
lost. Everything else in the paper, including the -1/4 exponent, follows from
taking square roots of that inequality and putting it into AdaGrad's proof.

## Assumptions

- Online convex optimization (§2.1): convex losses f_t, regret against a
  fixed comparator. Converted to stochastic convex optimization by
  online-to-batch. Deep networks are not convex, and the paper's
  experiments are on deep networks
- Gradients of bounded rank: rank(G_t) ≤ r for matrices, rank(mat_i(G_t)) ≤
  r_i per dimension for tensors, with r = (Π r_i)^(1/k). The bound carries
  √r, so a full-rank gradient pays √min(m, n)
- D = max_t ‖W_t − W*‖_F is finite. The algorithm as stated has no
  projection that would guarantee it, by choice: the projection is in the
  (L_t, R_t)-induced norm and "computationally expensive in large scale
  problems" (§3)
- The update uses the gradient of the round just observed, one function
  per round. The experiments use a batch-averaged gradient, which the
  paper notes changes nothing in the algorithm's form (§6)
- The block structure is per tensor: correlations between parameters in
  different tensors are "ignored entirely" (§5)
- Experimental setting: batch 128, a single Tesla K40, models from 1.65M to
  13.5M parameters. Nothing in it resembles the dense decoder-only,
  large-batch, multi-node setting the record's optimizer practices assume

## Key results

- **Theorem 7** (matrix case, Algorithm 1): regret ≤ √(2r) D
  Tr(L_T^(1/4)) Tr(R_T^(1/4)), with L_T = εI_m + Σ G_t G_tᵀ and R_T = εI_n
  + Σ G_tᵀ G_t, at η = D/√(2r). *Holds when:* convex losses, rank ≤ r.
  With ‖G_t‖₂ ≤ 1 and ε = 0, each trace is at most m T^(1/4) or n T^(1/4),
  so regret is O(√T), "the best possible" rate
- **Theorem 10** (order-k tensors, Algorithm 2): regret ≤ √(2r) D Π_i
  Tr((H_T^i)^(1/2k)), with each trace O(T^(1/2k)), so again O(√T)
- **Theorem 13** (diagonal variant, Appendix A): the same bound with D
  replaced by D_∞, the entrywise ℓ∞ distance. Memory O(m + n), time
  O(mn) per step. The proof is a sketch
- **Cost** (§1.1): memory m² + n² against m²n², root computation O(m³ +
  n³) against O(m³n³)
- **Step time** (Table 1, steps per second, batch 128, K40):

  | model | SGD | Adam | AdaGrad | Shampoo |
  |---|---|---|---|---|
  | CIFAR-10 ResNet-32 | 2.184 | 2.184 | 2.197 | 2.151 |
  | CIFAR-10 Inception | 3.638 | 3.667 | 3.682 | 3.506 |
  | CIFAR-100 ResNet-55 | 1.210 | 1.203 | 1.210 | 1.249 |
  | LM1B Transformer | 4.919 | 4.871 | 4.908 | 3.509 |

  These are with roots recomputed only every 20–100 steps. By the record's
  arithmetic, Shampoo is 1.5% and 3.6% slower than SGD on the CIFAR-10
  models, 3.2% faster on ResNet-55, and 28.7% slower on LM1B
- **Convergence** (§6.1, §6.2, Figures 2–4): training loss on CIFAR-10
  (ResNet-32, 2.4M; Inception, 1.65M) and CIFAR-100 (ResNet-55, 13.5M, no
  batch norm), and test log-perplexity on LM1B (Transformer, 9.8M,
  5 × 10⁵ steps), each against SGD with momentum, Adam and AdaGrad. On CIFAR,
  ten learning rates from 0.01 to 10.0 were swept per optimizer and the
  best "loss and error" kept. On LM1B Shampoo used its default η = 1.0
  untuned, and the baselines "various" settings. The test error rates
  quoted (5%, 7.5%, 24%) are what each *network* "is capable of
  reaching". They are not attributed to an optimizer

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The Kronecker product of Shampoo's square-rooted factors dominates full-matrix AdaGrad's statistic, scaled by 1/r | strong | Lemma 8, proved (§3); tensor case Lemma 11 (Appendix B) |
| C2 | Shampoo has O(√T) regret in online convex optimization | strong, in its setting | Theorems 7 and 10. The bound carries D, which the unprojected algorithm does not control, and √r |
| C3 | Shampoo converges "considerably faster" than SGD with momentum, Adam and AdaGrad on deep networks | weak | Figures 2–4: four models of at most 13.5M parameters, one curve each, no numbers in the text, no variance |
| C4 | Shampoo's runtime per step is comparable to SGD's, AdaGrad's and Adam's | moderate on CNNs, contradicted on the Transformer | Table 1: within 4% on the three CIFAR models, 28.7% slower on LM1B. With roots amortized over 20–100 steps |
| C5 | Recomputing roots every 20–100 steps has "almost no impact on accuracy" | unsupported | §6, one sentence. No arm with per-step roots is shown |
| C6 | Falling back to diagonal above about 1,200 per dimension costs nothing | unsupported | §5, "no apparent sacrifice in performance". No comparison shown |
| C7 | Momentum at 0.9 "slightly improved" convergence | unsupported | §6, one sentence. No arm without momentum is shown |
| C8 | Shampoo needs no knowledge of the model's structure, unlike K-FAC | strong, as a design property | §1.2, §5: the optimizer sees only tensor shapes. No comparison with K-FAC is run |

## Method

For each tensor of the model separately:

1. **Statistics.** For each dimension i, add the gradient's contraction
   with itself over every other dimension, G^(i) = mat_i(G) mat_i(G)ᵀ, to
   an n_i × n_i accumulator H^i initialized at εI. For a matrix that is L
   += GGᵀ and R += GᵀG. The sums are never decayed; it is AdaGrad's
   accumulation, not Adam's moving average
2. **Precondition.** Multiply the gradient along each dimension i by
   (H^i)^(-1/2k), computed by SVD. Order does not matter, since the
   mode products commute
3. **Step.** W ← W − η G̃. By Lemma 12 this equals the flattened gradient
   preconditioned by ⊗_i (H^i)^(1/2k), so the analysis is AdaGrad's with
   Lemma 11 in place of the full-matrix bound
4. **As run** (§5, §6), not as analysed: dimensions above about 1,200 use
   diag(G^(i)) instead, roots refreshed every 20–100 steps, momentum 0.9
   on the gradient, statistics updated once per batch of 128

A consequence the paper does not state, by the record's arithmetic. Take
Algorithm 1 with no accumulation, so L = GGᵀ and R = GᵀG, and ε = 0. Write
G = UΣVᵀ. Then L^(-1/4) G R^(-1/4) = UΣ^(-1/2)Uᵀ · UΣVᵀ · VΣ^(-1/2)Vᵀ = UVᵀ.
That is the orthogonalized gradient, the step Muon takes. The -1/4 exponent
this paper derives for convex regret is exactly the one at which a
memoryless Shampoo step reduces to that.

## Concepts

- **Preconditioner** — here, the matrix H_t in w ← w − η H_t^(-1) g. In
  Shampoo H_t = L_t^(1/4) ⊗ R_t^(1/4) is never formed, only its factors
- **Matricization mat_i(A)** — the tensor reshaped to n_i × (Π_(j≠i) n_j),
  its slices along dimension i as rows
- **Contraction A^(i)** — mat_i(A) mat_i(A)ᵀ, the n_i × n_i second-moment
  matrix of the tensor along dimension i
- **Diagonal Shampoo** — the variant that keeps only the diagonals of L and
  R. It differs from diagonal AdaGrad: the scale of coordinate (j, k) is
  L_jj^(-1/4) R_kk^(-1/4), a rank-one factorization of the per-coordinate
  scale rather than a free one
- **Delayed update** — the paper's name for recomputing the roots only
  every 20–100 steps while the statistics keep accumulating

## Connections

Shampoo is AdaGrad's full-matrix variant (Duchi, Hazan and Singer, 2011,
the paper's reference [6], not yet in the record) made tractable. The
accumulation, the -1/2 total exponent and the proof technique all come
from there, with Lemma 2 from the same authors' earlier unified analysis of
adaptive regularization. K-FAC is the contrast drawn in §1.2: also a Kronecker
factorization per layer, but of the Fisher, needing the network's
structure and samples from its predictive distribution. [LIT-768](../literature.d/LIT-768.md) is the
record's account of that curvature family. The LM1B model is the
Transformer of [LIT-008](../literature.d/LIT-008.md). The baselines include Adam ([LIT-001](../literature.d/LIT-001.md)).

Its descendants in the record are SOAP ([LIT-157](../literature.d/LIT-157.md)), which shows Shampoo at
the 1/2 power is Adafactor in Shampoo's eigenbasis and runs Adam there
instead, and Distributed Shampoo ([LIT-158](../literature.d/LIT-158.md)), Meta's sharded implementation.
The Shampoo of [LIT-462](../literature.d/LIT-462.md)'s depth sweeps, "Shampoo-AdamW", carries an AdamW
graft that this paper does not have.

## Recommendations

- **R1** — When a full-matrix preconditioner is wanted for a weight matrix,
  factor it per dimension, L = ΣGGᵀ and R = ΣGᵀG, rather than over the
  flattened parameters. *Topic:* training-optimization. *Status:* standard
  in the lineage. *Strength:* strong as a cost and bound argument (C1, C2),
  weak as an empirical claim about deep networks (C3). *Applies when:*
  each dimension is small enough to root, about 1,200 in this paper
- **R2** — Amortize the root computation over many steps. *Strength:*
  none from this paper (C5). [LIT-157](../literature.d/LIT-157.md) reports that this degrades Shampoo at
  360M–660M, so it should not be taken from here as safe
- **R3** — Above a dimension threshold, fall back to a diagonal factor for
  that dimension only, keeping the others full. *Strength:* none measured
  (C6). It is the paper's engineering default

## Bearing on the record

**No practice cites this paper, and none should take it as its source for
an empirical claim.** Its evidence is the theorem. Its experiments are
small, single-run and unquantified. What the record cites about Shampoo
comes from its descendants, [LIT-157](../literature.d/LIT-157.md) and [LIT-158](../literature.d/LIT-158.md), and the readings below
check those citations against the original.

**[SOTA-165](../practices.d/SOTA-165.md)** (matrix preconditioning as a class) is where this paper
belongs, as the origin of one branch, and it is **evidence for the class's
cost argument and nothing more**: it shows why a factored matrix
preconditioner is affordable (C1, cost), not that it trains deep networks
faster at scale. Two sentences of [SOTA-165](../practices.d/SOTA-165.md) are incomplete against it.
"Shampoo and SOAP do it by approximating a second-moment matrix and
inverting it" understates what Shampoo does: it applies an inverse
*fractional* root, -1/4 per side, and that exponent is the content.
The Members list names Muon and SOAP but not Shampoo, whose original is
now in the record, and whose memoryless form reduces to Muon's step (see
Method).

**[SOTA-168](../practices.d/SOTA-168.md)** (SOAP instead of Shampoo) reads "Shampoo at the 1/2 power" as
the object SOAP improves. That variant is not this paper's. The original
exponent is -1/4 per side, -1/2k in general, derived from the regret bound.
[SOTA-168](../practices.d/SOTA-168.md)'s own claim is about [LIT-157](../literature.d/LIT-157.md)'s comparison and is not wrong, but a
reader meeting "Shampoo" there should know it means a later variant. Its
failure-mode section ("eigendecompose less often… degrades performance")
**contradicts** this paper's C5 ("almost no impact on accuracy"). C5 is
unmeasured and [LIT-157](../literature.d/LIT-157.md)'s is a measurement, so the record's position is the
right one. The disagreement is worth a line in [SOTA-168](../practices.d/SOTA-168.md), because the 2018
sentence is the one an implementer is likely to have read.

**[LIT-158](../literature.d/LIT-158.md)** describes Shampoo as "a coarse Kronecker-product approximation
to full-matrix AdaGrad" in the AdaGrad family. That is correct (§1.2,
Lemma 8). Strictly, the factored matrix is an upper bound on full AdaGrad's
statistic up to 1/r, not an approximation with a stated error.

**[LIT-157](../literature.d/LIT-157.md)** is correct about this paper as far as it goes. Its "about 20%
better than Shampoo" compares against a later implementation of Shampoo,
not this paper's TensorFlow optimizer, so it is not a measurement of the
2018 algorithm.

**[LIT-768](../literature.d/LIT-768.md)** says KFAC and Shampoo are "not the same object", and that the
tutorial "supplies no comparison". This paper supplies one, qualitatively
and without an experiment (§1.2, C8): K-FAC factors the Fisher of a
generative model using the network's structure, Shampoo factors the
gradient's own second moments knowing only tensor shapes. That agrees with
[LIT-768](../literature.d/LIT-768.md)'s reading and is now in the record.

**[THEORY-024](../theory.d/THEORY-024.md)** says "the record recommends both" muP and Shampoo, citing
[SOTA-143](../practices.d/SOTA-143.md) and [SOTA-168](../practices.d/SOTA-168.md). [SOTA-168](../practices.d/SOTA-168.md) recommends SOAP *instead of* Shampoo, so
the record recommends no form of Shampoo itself. The theory's mathematical
claim is untouched. The record's arithmetic in Method adds a fact it can
use: memoryless Shampoo at this paper's -1/4 exponent is exactly
orthogonalization. Whether the "Shampoo" of [LIT-438](../literature.d/LIT-438.md) §4.1 is the
accumulating algorithm here or that memoryless form was not checked from
this reading. It matters, because the accumulation is what this paper's
theorem is about.

**[SOTA-001](../practices.d/SOTA-001.md)** (Adam as the default) is not moved. The comparison with Adam
([LIT-001](../literature.d/LIT-001.md)) is a curve on models of at most 13.5M parameters.

**[SOTA-144](../practices.d/SOTA-144.md), [SOTA-275](../practices.d/SOTA-275.md), [SOTA-276](../practices.d/SOTA-276.md), [THEORY-037](../theory.d/THEORY-037.md) and [LIT-462](../literature.d/LIT-462.md)** name
"Shampoo-AdamW" as one optimizer under which depth transfer holds. That is
a grafted descendant, and nothing in this paper bears on it.

## Limitations

- Every optimizer comparison is a plot with no number in the text, one run
  per optimizer, no seeds or variance
- The models are 1.65M to 13.5M parameters at batch 128. The one
  Transformer is 9.8M parameters, and on it Shampoo ran 28.7% slower per
  step
- The LM1B comparison tuned the baselines' learning rates and not
  Shampoo's. The CIFAR comparison swept ten learning rates for each and
  selected on "loss and error", unspecified which split
- No wall-clock convergence comparison: Table 1 gives steps per second
  and the figures give epochs or steps, and the two are never combined
- The four heuristics actually run (batching, momentum, delayed roots,
  diagonal fallback) are each asserted harmless or helpful and none is
  ablated
- The theory is convex and does not bound D. Its √r factor is not
  discussed for full-rank gradients
- Of this note: Figures 2–4 were not read, so the convergence results are
  recorded only as the text describes them. The ICML 2018 version was not
  compared with arXiv v2

## Open questions

- At what scale does the delayed-root claim (C5) stop holding? [LIT-157](../literature.d/LIT-157.md)
  says it fails at 360M–660M. This paper's 20–100 steps on 10M-parameter
  models is the only other data point, and it is unmeasured
- Is the -1/4 exponent right outside the convex case? SOAP's equivalence
  is stated at 1/2, and this paper gives no experiment on the exponent
- Does the accumulated (AdaGrad-style, never decayed) statistic or an
  exponential moving average train better at scale? The paper uses the
  former because its theorem does
- What is Shampoo's wall-clock advantage on the Transformer, given 28.7%
  slower steps and a curve with no numbers?
