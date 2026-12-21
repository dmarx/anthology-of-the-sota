---
number: 479
status: 'Read'
formerly:
- NOTE-tmpeya9i
paper: 'LIT-894'
title: 'Adaptive Subgradient Methods for Online Learning and Stochastic Optimization'
version: 1
date: '2026-12-09'
summary: >-
  Per-coordinate steps scaled by the root of accumulated squared gradients,
  with regret that competes with the best diagonal proximal matrix in
  hindsight up to a factor set by the domain. The proof needs the proximal
  term never to shrink. Tested only on linear models in one online pass,
  where it beats RDA and FOBOS throughout and loses to Passive-Aggressive on
  MNIST (0.066 against 0.062) and to AROW on census income. Full-matrix
  AdaGrad is analysed and never run. Read in full, appendices included.
---

<!-- pattern-ok-file: retired-citations SOTA-286, THEORY-045 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-479: Adaptive Subgradient Methods for Online Learning and Stochastic Optimization

Read in full from the JMLR PDF as extracted text: seven sections,
Appendices A–G (the full-matrix example, technical lemmas, proofs and the
ℓ1 derivations) and the references. The COLT 2010 preliminary version was
not compared. The plots in Figures 5, 6 and 7 were not inspected. Figure 6's
values are also in Table 4. Figures 5 and 7 are recorded only as the text
describes them.

## Contribution

A way to choose the proximal term of an online subgradient method from the
gradients seen so far, with a regret bound that competes with the best
fixed choice in hindsight. Before it, the proximal term in mirror descent or
dual averaging was fixed or multiplied by a scalar schedule such as √t
(§1.4). The diagonal instance gives each coordinate its own step size, and
the paper derives closed-form or near-closed-form updates for ℓ1, ℓ1-ball,
ℓ2, ℓ∞ and mixed-norm regularization, with lazy updates for sparse
gradients.

## Key insight

**Spend step size where the gradient has been quiet.** The gradient terms
in a regret bound are Σ_t ⟨g_t, S⁻¹ g_t⟩ for whatever metric S the method
uses. Minimizing that sum over diagonal S with a trace budget gives
s_i ∝ ‖g_1:T,i‖₂ (§3, Eq. 12), so the best fixed metric in hindsight scales
each coordinate by the root of its accumulated squared gradient. AdaGrad
uses the running version of that answer. A rare feature has a small
accumulator and so takes large steps when it does appear. The paper's own
gloss: "each time an infrequent feature is seen, the learner should 'take
notice'" (§1).

## Assumptions

- **Online convex optimization.** Each f_t and the regularizer φ are closed
  convex functions, and X is a closed convex set. The guarantee is regret
  against a fixed comparator x* (Eq. 2). Stochastic optimization enters
  only through the standard online-to-batch conversion (§1, §7)
- **A bounded domain for the clean statements.** Corollaries 1 and 6 need
  D∞ = sup ‖x − x*‖∞, and the stepsize that minimizes the bound is
  η = D∞/√2. For dual averaging, η = ‖x*‖∞
- **ψ_t is monotonically non-decreasing**, ψ_t+1(x) ≥ ψ_t(x), and
  1-strongly convex in a time-varying seminorm (§2). The accumulator
  s_t = ‖g_1:t,i‖₂ satisfies this by construction. The divergence terms
  telescope because s_t+1 − s_t ≥ 0 (Eq. 14)
- **δ.** Mirror descent works for any δ ≥ 0. Dual averaging needs
  δ ≥ max_t ‖g_t‖∞ (diagonal) or ≥ max_t ‖g_t‖₂ (full). §1.1 says δ "can be
  set to 0" in practice. δ is added to the root, δ + √Σ g², not inside it
- **The setting of every experiment**: linear predictors, one example per
  step, one pass, convex losses (hinge, ranking hinge, multiclass hinge).
  MNIST is made linear by 3,000 Gaussian-kernel features per class. There is
  no neural network, no minibatch, and no momentum baseline

## Key results

- **Theorem 5** (diagonal). Mirror descent: R(T) ≤ (1/2η) max_t ‖x* − x_t‖²∞
  Σ_i ‖g_1:T,i‖₂ + η Σ_i ‖g_1:T,i‖₂. Dual averaging: the same shape with
  (δ/η)‖x*‖²₂ + (1/η)‖x*‖²∞ in front
- **Corollary 1 / 6.** With η = D∞/√2,
  R(T) ≤ √2 D∞ Σ_i ‖g_1:T,i‖₂ = √(2d) D∞ √(inf_s Σ_t ‖g_t‖²_diag(s)⁻¹)
  over s ≥ 0 with ⟨1, s⟩ ≤ d. The identity is in the feasible set, so on
  the box {‖x‖∞ ≤ 1} the bound is no worse than online gradient descent's
  (Eq. 6), where D₂ = 2√d against D∞ = 2
- **Sparse heavy-tailed example** (§1.3): feature i present with
  probability min{1, c·i^−α}. AdaGrad's bound is
  O(max{log d, d^(1−α/2)} √T) against online gradient descent's O(√(dT)),
  "exponentially smaller in the dimension" for α ≥ 2. Both are upper bounds
- **Adversarial example** (§1.3.1, Appendix A): a sequence on which
  AdaGrad suffers loss at most d while gradient descent with η/√t suffers
  Ω(d/ε). Built for the purpose
- **Relative optimality** (§3, citing McMahan and Streeter): within a factor
  √2·R/r of the best diagonal proximal matrix in hindsight, with
  R/r = d^(1/p) for an ℓp ball
- **Theorem 7 / Corollary 11** (full matrix): R(T) ≤ √2 D tr(G_T^½) =
  √(2d) D √(inf_S Σ_t g_tᵀ S⁻¹ g_t) over S ⪰ 0 with tr(S) ≤ d. Lower than
  diagonal when a rotation makes the gradients sparse
- **Corollary 12** (block-diagonal, §7): the same bound with G_T replaced by
  its block-diagonal part
- **RCV1** (Table 1, hinge with ℓ1, four 75/25 splits averaged, one pass):
  test error, with non-zero fraction where given.

  | | RDA | FOBOS | Ada-RDA | Ada-FOBOS | PA | AROW |
  |---|---|---|---|---|---|---|
  | ECAT | .051 (.099) | .058 (.194) | .044 (.086) | .044 (.238) | .059 | .049 |
  | CCAT | .064 (.123) | .111 (.226) | .053 (.105) | .053 (.276) | .107 | .061 |
  | GCAT | .046 (.092) | .056 (.183) | .040 (.080) | .040 (.225) | .066 | .044 |
  | MCAT | .037 (.074) | .056 (.146) | .035 (.063) | .034 (.176) | .053 | .039 |

  Stepsizes for RDA and FOBOS were chosen by multiple passes, picking the
  run with fewest training mistakes. How the adaptive variants' η was set
  is not stated. Logistic loss is said to be "qualitatively and
  quantitatively very similar" and not shown
- **ImageNet ranking** (Table 2): 15,000 per-noun linear rankers on
  10,000-dimensional sparse visterms, 100,000 pairwise steps each, about
  2M training and 1M test images, four sets of rankers per algorithm.
  Average precision 0.6022 (AdaGrad-RDA, ℓ1), 0.5813 (AROW), 0.5581 (PA),
  0.5042 (RDA). Precision at 1: 0.8502, 0.8597, 0.8455, 0.7496. AROW leads
  at k = 1, 3, 5 and 10. AdaGrad keeps 73% of features non-zero
- **MNIST** (Table 3, 30,000-dimensional kernel features, stepsize chosen
  on the first 5,000 examples): PA 0.062, Ada-RDA 0.066, RDA 0.108. With
  ℓ1/ℓ2 at λ = 5·10⁻⁴, 0.100 at 57% non-zero rows against 0.138 at 88%. At
  λ = 10⁻³, 0.137 at 14% against 0.192 at 53%
- **Census income** (Table 4, 4,001 binary features, ten shuffles): on the
  full training set AROW 0.044, Ada-RDA 0.047, PA 0.048, RDA 0.050. With ℓ1,
  Ada-RDA 0.049 at 3.7% non-zero against RDA 0.051 at 5.0%. AROW is lowest
  at every training fraction from 0.05 to 1
- **Sparsity sweep** (§6.5, Figure 7, RCV1): λ from 10⁻⁸ to 10⁻¹. Once more
  than about 1% of coefficients are non-zero, AdaGrad-RDA "matches" AROW,
  which is fully dense

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Diagonal AdaGrad's regret is within a domain-dependent factor of the best diagonal proximal matrix in hindsight | strong | Theorem 5, Corollaries 1 and 6, proved for online convex problems. The factor is √d on an ℓ2 ball |
| C2 | On sparse, heavy-tailed features the adaptive bound can be exponentially smaller in d than gradient descent's | strong, as a statement about bounds | §1.3, by Jensen on an assumed feature distribution. It compares two upper bounds, not two losses |
| C3 | Full-matrix AdaGrad attains lower regret when some rotation makes the gradients sparse | strong in theory, untested | Theorem 7, Corollary 11, Appendix A. Never run (§7) |
| C4 | Adaptive methods outperform non-adaptive subgradient algorithms | moderate against RDA and FOBOS; does not hold against PA everywhere | Tables 1–4: linear models, one pass, 4–10 repetitions, variance asserted at 10⁻⁵–10⁻⁶ and not shown. PA wins on MNIST, 0.062 against 0.066 |
| C5 | The method "significantly simplifies setting a learning rate" | unsupported empirically | Abstract. The bound's optimal η is D∞/√2, which needs the domain. The ImageNet experiment cross-validates "the choice of initial stepsize for each algorithm" and none varies it |
| C6 | Adaptive ℓ1 dual averaging gives sparser and more accurate predictors than non-adaptive RDA | moderate | Tables 1, 3, 4. Adaptive FOBOS is denser than FOBOS on RCV1 |
| C7 | Block-diagonal statistics interpolate between the diagonal and full-matrix methods | strong in theory, untested | Corollary 12, proposed in the conclusion |

## Method

Algorithm 1 (diagonal). For t = 1…T: receive g_t, update
s_t,i = ‖g_1:t,i‖₂ = √(Σ_τ g²_τ,i), set H_t = δI + diag(s_t) and
ψ_t(x) = ½⟨x, H_t x⟩, then take either

- **dual averaging**: x_t+1 = argmin_x η⟨ḡ_t, x⟩ + ηφ(x) + (1/t)ψ_t(x),
  with ḡ_t the average gradient, or
- **composite mirror descent**: x_t+1 = argmin_x η⟨g_t, x⟩ + ηφ(x) +
  B_ψt(x, x_t).

With φ = 0 and X = ℝ^d, mirror descent is x_t+1,i = x_t,i − η g_t,i /
(δ + s_t,i). With φ = λ‖x‖₁ each coordinate is soft-thresholded at its own
rate: dual averaging gives x_t+1,i = sign(−ḡ_t,i) (ηt/H_t,ii)
[|ḡ_t,i| − λ]₊ (Eq. 19), so the effective step grows linearly in t when
H_t,ii is small. Coordinates whose gradient is zero can be updated lazily
when next touched (§5.1). Algorithm 2 replaces diag(s_t) with G_t^½,
G_t = Σ g gᵀ.

## Concepts

- **Proximal function ψ_t** — the strongly convex term that keeps the
  update near the previous iterate, or near the origin in dual averaging.
  The paper calls it proximal rather than "regularization" to keep it apart
  from the statistical regularizer φ (footnote 1)
- **g_1:t,i** — the i-th row of the matrix of stacked gradients, the
  history of coordinate i. Its ℓ2 norm is the diagonal accumulator
- **G_t** — the outer-product matrix Σ_τ g_τ g_τᵀ. Full-matrix AdaGrad
  uses its square root
- **Regret** — R(T) = Σ_t [φ_t(x_t) − φ_t(x*)] against a fixed comparator
- **Composite mirror descent / FOBOS and regularized dual averaging (RDA)**
  — the two base updates the analysis covers

## Connections

Builds on Zinkevich's online gradient descent, Nesterov's primal-dual
subgradient method and Xiao's regularized dual averaging, and on FOBOS and
composite mirror descent from Duchi and coauthors. Lemma 4 is credited to
Auer and Gentile (2000). McMahan and Streeter (2010), concurrent and
independent, propose "a very similar" algorithm and analyse it by
competitive ratio. None of these is in the record. AROW and
Passive-Aggressive are the baselines.

Downstream, Adam ([LIT-001](../literature.d/LIT-001.md)) keeps the per-coordinate scaling and
replaces the sum with an exponential average, and AMSGrad ([LIT-018](../literature.d/LIT-018.md))
locates Adam's convergence failure in exactly that replacement. Distributed
Shampoo ([LIT-158](../literature.d/LIT-158.md)) describes Shampoo as a Kronecker-factored approximation to
the full-matrix algorithm of §4, applied block by block, which is close to
the block-diagonal interpolation of Corollary 12. The Shampoo paper itself
is being filed separately. Wager et al. ([LIT-396](../literature.d/LIT-396.md)) relate dropout's
regularizer to a close relative of AdaGrad.

## Recommendations

- **R1** — For high-dimensional sparse linear models trained online, give
  each coordinate its own step size from its accumulated squared gradients
  rather than a global schedule. *Topic:* training-optimization. *Status:*
  standard. *Strength:* moderate (C1, C4). *Applies when:* convex losses,
  sparse features, one-example updates
- **R2** — To get sparse online models, pair the adaptive metric with ℓ1 in
  dual averaging (AdaGrad-RDA) rather than in FOBOS. *Strength:* moderate
  for RDA over non-adaptive RDA (C6). The FOBOS comparison is one table
- **R3** — Use δ outside the root and small, or zero, for the mirror-descent
  form. *Strength:* none empirically. δ is never varied in §6
- **R4** — Full-matrix or block-diagonal statistics when gradients are
  correlated. *Strength:* theory only (C3, C7). No run in this paper

## Bearing on the record

**It is the origin, not the evidence, for the record's adaptive-optimizer
practices.** [SOTA-001](../practices.d/SOTA-001.md) says "Adam combines AdaGrad's per-parameter scaling
with RMSProp's decaying average". That is a correct account of lineage,
and it is adoption in [DP-005](../../docs/design-principles.md#dp-5)'s sense: this paper's evidence for
per-coordinate scaling is linear models trained one example at a time, and
nothing in it bears on Adam as a default for neural networks. The sentence
that follows in [SOTA-001](../practices.d/SOTA-001.md), "insensitive to gradient scale and so usable
without the per-problem tuning SGD with momentum needs", is the
abstract's C5 in a later form. Here it is unsupported: every experiment
tunes the stepsize. [SOTA-003](../practices.d/SOTA-003.md)'s "the main practical argument for adaptive
methods" rests on Adam's §2.1 ([LIT-001](../literature.d/LIT-001.md)), not on this paper, and nothing here
changes it.

**It confirms the reading that [LIT-018](../literature.d/LIT-018.md) and its note [NOTE-073](NOTE-073.md) give of
AdaGrad.** [NOTE-073](NOTE-073.md) says Adagrad, "which accumulates without forgetting,
does not have" Adam's failure, and uses Adagrad's immunity as the control
for its C3. That is right, and this paper shows why: §2 assumes ψ_t+1 ≥ ψ_t,
and Theorem 5's divergence terms telescope only because s_t never
decreases (Eq. 14). An exponential average violates the assumption the
proof states. This is evidence, a proof, in the convex online setting both
papers share.

**It is the theoretical root of [SOTA-165](../practices.d/SOTA-165.md), and only the theoretical one.**
[SOTA-165](../practices.d/SOTA-165.md) recommends matrix preconditioning over entrywise scaling on the
strength of [LIT-156](../literature.d/LIT-156.md)'s tuned comparison and [LIT-157](../literature.d/LIT-157.md)'s equivalence. Corollary
11 is the first statement of why the class should win: full-matrix regret
is lower when a rotation makes the gradients sparse. But this paper never
runs the full-matrix algorithm and judges it confined to "a few thousand
dimensions" (§5). It is a reason to expect [SOTA-165](../practices.d/SOTA-165.md), not evidence for it.
[LIT-158](../literature.d/LIT-158.md)'s and [LIT-768](../literature.d/LIT-768.md)'s description of Shampoo as an approximation to
full-matrix AdaGrad agrees with §4 and Corollary 12.

**It does not move the generalization argument.** [LIT-476](../literature.d/LIT-476.md) (§3.3), with
[THEORY-045](../theory.d/THEORY-045.md) and [SOTA-286](../practices.d/SOTA-286.md) after it, proposes that adaptive optimizers
generalize worse. This paper's test errors favour AdaGrad over RDA and
FOBOS, but on convex linear models after one pass, where regret converts
into a generalization bound. That is a different regime, and it is neither
evidence for the argument nor against it. Likewise [SOTA-221](../practices.d/SOTA-221.md)'s tuned Adagrad
at batch 16K (55.4% top-1) is a measurement this paper's batch-of-one
experiments cannot speak to.

**What it could source.** No practice in the record recommends
per-coordinate adaptivity for sparse online learning, R1, and no theory
states C1 as the reason per-parameter scaling helps. Either would be filed
from convex, linear evidence and would have to say so.

## Limitations

- Every experiment is a linear model on convex losses, one example per
  step, one pass. No neural network, no minibatch, no momentum baseline
- Variance is asserted ("on the order of 10⁻⁵" for ImageNet, 10⁻⁶ for
  census and the sweep) and not shown. RCV1 averages four splits, census
  ten shuffles. MNIST's repetition count is not given
- The adaptive variants' stepsize selection is described for ImageNet and
  not for RCV1, MNIST or census
- The regret comparisons with gradient descent are between upper bounds,
  and the dramatic ones (§1.3.1, Appendix A) are constructed sequences
- The full-matrix and block-diagonal algorithms are analysed only
- δ is set by the analysis or to 0, and never varied
- The effective step size of a coordinate only falls. The paper does not
  discuss that cost
- Of this note: Figures 5 and 7 were not inspected. The COLT 2010 version
  was not compared

## Open questions

- Does full-matrix or block-diagonal AdaGrad beat diagonal in practice, and
  at what dimension does it stop being affordable? §7 asks the first;
  the record's matrix-preconditioning line is the later answer
- Does per-coordinate adaptivity simplify stepsize choice, measured as
  sensitivity to η against RDA or SGD? No experiment here tests it
- What does never forgetting cost when gradients are non-stationary, as in
  a neural network's training? The paper's setting never raises it
