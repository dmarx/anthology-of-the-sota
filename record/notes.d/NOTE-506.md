---
number: 506
status: Read
formerly:
- NOTE-tmpzbrxn
paper: LIT-933
title: 'Tensor Programs VI: Feature Learning in Infinite-Depth Neural Networks'
version: 1
date: '2026-12-09'
summary: >-
  Depth-µP is a 1/√L branch multiplier plus, under Adam, a 1/√L hidden
  learning rate. Among multiplier and update exponents it alone keeps
  one-layer blocks stable, learning and diverse, by claims proved only for
  linear nets. Transfer is measured on CIFAR-10 MLP resnets, width 256,
  training loss, 5 seeds, where the 1/L "ODE" alternative shifts and
  trains worse. For two-layer blocks and Transformers it argues no
  multiplier-and-rate rule transfers robustly. Its Megatron sweep, about
  4B tokens, transfers only at the end of training. Read in full at arXiv
  v5, appendices included.
---
<!-- pattern-ok-file: retired-citations SOTA-144, SOTA-275, SOTA-276, THEORY-024 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-506: Tensor Programs VI: Feature Learning in Infinite-Depth Neural Networks

Read in full from the arXiv v5 PDF (12 October 2023) as extracted text:
ten sections, references and Appendices A–G. The proofs of Appendix C
(convergence of the linear limit for `L = 2^k`) were followed in outline,
not line by line. Every plot was read only through its caption and the
text that describes it, and through axis labels that survived extraction.
No loss value is given anywhere in the text, so every comparison of loss
here is the paper's description of a curve.

## Contribution

The depth analogue of µP's classification. For a residual network whose
blocks each hold one layer, the paper classifies every way of scaling the
branch multiplier and the update size with depth, by what the
width-then-depth limit does. One choice, `α = γ = 1/2`, is stable,
non-trivial, faithful, learns features and keeps neighbouring layers
different. It is named Depth-µP and shown, at small scale, to transfer
the learning rate and the multiplier across depth. The second
contribution is a negative one: with two or more layers per block, which
includes every Transformer, the same scaling linearizes the block, and the
paper argues that no choice of multiplier and learning rates fixes that.

## Key insight

**A sum of L random contributions is √L, and a sum of L correlated
updates is L.** At initialization the blocks' outputs are independent, so
a `1/√L` multiplier keeps their sum `Θ(1)`. In training the updates are
correlated across blocks, so each block's update must contribute `Θ(1/L)`,
which with the `1/√L` multiplier means a weight update of `Θ(1/√L)`. Both
can be maximal at once, and that is the paper's point (§3, §7): there is
no trade-off between a large initialization and a large update. A larger
multiplier, `α > 1/2`, swamps the initial randomness, after which
neighbouring layers receive nearly the same gradient and learn nearly the
same thing. The paper calls that redundancy and measures it.

## Assumptions

- **Block depth 1.** `x^l = x^{l−1} + a L^−α MS(φ(W^l x^{l−1}))`: one
  biasless linear layer, a nonlinearity and **mean subtraction** `MS`, on
  every block (§6.3). The theory covers mean subtraction, not LayerNorm,
  and the LayerNorm result is one experiment (Figure 12)
- **Width to infinity first, then depth**, with µP in width (Table 2).
  The paper reads this as `1 ≪ depth ≪ width`
- **The general classification is heuristic.** "We state the results as
  'claims' instead of theorems", with heuristic proofs in Appendix F.4
  and rigorous versions only for linear residual networks under SGD in
  Appendix D (§7). For the linear limit, existence of the solution of the
  integral equations is assumed, not proved, and convergence is proved
  only for `L` a power of 2 (§4.3, Appendix C.3). Claim E.1, that the
  nonlinear limit is a Gaussian process, is a claim with a heuristic
  justification
- **Entrywise optimizers** with the gradient rescaled so the optimizer's
  input is `Θ(1)` (Definition 6.1). Adam's epsilon and weight decay play
  no part, and no weight decay is used
- **Experiments**: CIFAR-10 MLP resnets of width 256, Adam, batch 64,
  50 epochs (about 39,000 steps), base depth 8, **input and output layers
  frozen**, training log-loss averaged over 1,000-step slices, 5 seeds
  for Figure 10's intervals. Seed counts for the other figures are not
  stated. The Megatron runs: Common Crawl, 3,900 steps with 500 warm-up
  and cosine decay, sequence 4,096, batch 256, about 4B tokens a run,
  depths 8 to 128. Width, optimizer and seeds are not stated

## Key results

- **Claim 7.1**: stable at initialization iff `α ≥ 1/2`. Not new, as the
  paper says (Hayou et al.). Proved for the linear case (D.1)
- **Claim 7.2**: given that, stable in training iff `α + γ ≥ 1` and
  non-trivial iff `α + γ ≤ 1`, so both iff `α + γ = 1`
- **Claim 7.3**: faithful (pre-activations `Θ(1)`) iff `α ∈ [1/2, 1]`
- **Claim 7.4**: for `α ∈ (1/2, 1]` the network is redundant, with feature
  diversity exponent `κ = 0`
- **Claim 7.5**: `α = γ = 1/2` is the unique parametrization that is
  stable, non-trivial, faithful, learns features and has `κ = 1/2`
- **The rules** (Table 1, §1): multiplier `a/√L`; SGD learning rate `η`,
  unchanged; Adam learning rate `η/√L`. Under Adam the effective rate goes
  as `L^−γ`, so a 1/L multiplier pairs with an unscaled Adam rate and a
  `1/√L` multiplier needs a `1/√L` rate
- **Linear check** (Figures 8 and 9): 64-layer linear networks trained for
  10 SGD steps on MNIST approach the computed infinite-width values as
  width runs from 2^7 to 2^13. The computed infinite-width values settle
  as depth runs from 2^4 to 2^9
- **Learning-rate transfer** (Figure 10, top): under Depth-µP the optimum
  "is concentrated around 10⁻³" from `L = 2^6`, with a "mild shift" below
  that, and training loss improves with depth. Middle row, multiplier
  without rate scaling, `(1/2, 0)`: the optimum "shifts significantly".
  Bottom row, no depth scaling: it shifts more, and very deep models do
  worse even at their best rate. Standard parametrization fails
  numerically at 2^9 and 2^10 (Figure 20)
- **The 1/L alternative** (Figure 11): `(α, γ) = (1, 0)` shifts the optimal
  learning rate with depth, upward, and its training loss is worse than
  Depth-µP's in Figure 10
- **With LayerNorm** (Figure 12): absolute value, pre-LN on the block
  input, mean subtraction kept. Depth-µP holds the optimum and `(1/2, 0)`
  shifts it
- **Multiplier transfer** (Figure 13): the optimal `a` converges with depth
- **Feature diversity** (Figures 17–19): at step 1,000 and depths 2^8 to
  2^13, Depth-µP's layer-to-layer difference grows like `ε^{1/2}`; the ODE
  scaling's moves from `ε^{1/2}` toward `ε` as depth grows. Under
  Depth-µP absolute value gives flatter curves than ReLU. Both drift
  slowly upward with `L` and `t`, which the paper says it does not
  understand for Depth-µP
- **Absolute value and pre-nonlinearity** (Figures 2 and 3): absolute
  value trains to lower loss than ReLU. Pre-nonlinearity blocks transfer
  but stop gaining past 8 layers
- **Block depth 2** (§9, Figures 4–7, 21): worse than block depth 1 at
  equal parameter count. For ReLU without LayerNorm the gap closes by step
  38,000; for absolute value with LayerNorm it does not. The optimum
  shifts with depth. The best learning-rate–multiplier contour changes
  slope from −2 at 2^1 blocks to −1 at 2^10
- **Megatron** (§10.3, Figures 14–16): loss insensitive to the multiplier
  `a` across 2^−4 to 2^1. Deeper worse early, better by the end. The
  optimum in raw learning rate is depth-invariant mid-run and goes like
  `1/√L` at the end. The 1/√L rule "transfers the maximum viable learning
  rate better in either case" (Figure 16 caption)
- **Figures 3, 15 and 16, rendered** (added 2026-12-10, pages 18 and 28
  rendered from the PDF while filing practices; values read approximately
  off the plots). Figure 3: minimum training log-loss for absolute value
  and ReLU is level at 2 blocks, and the absolute value is lower from 4 to
  1,024 blocks by roughly 0.3 to 0.6 (about −4.0 against −3.5 at 1,024).
  Figure 15: min log-loss at the slice labelled 32768:65536 runs from about
  2.288 at 8 layers to 2.307 at 128, and at the final slice from about 2.12
  to 1.99. Read as sequence counts (3,900 steps of 256), the first slice is
  steps 128–256, inside the 500-step warmup, and Figure 16's mid-run slice
  (327680:360448) is steps 1,280–1,408, about a third of the run. Figure
  16's left panel is plotted against raw η, its right against η√L

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | For block depth 1, `α = γ = 1/2` is the only depth scaling that is stable, non-trivial, faithful and maximally diverse | moderate | Claims 7.1–7.5: rigorous for linear SGD networks (Appendix D), heuristic otherwise (F.4). Figures 17–18 measure the diversity exponents |
| C2 | Depth-µP transfers the optimal learning rate and multiplier across depth | moderate | Figures 10, 12, 13: CIFAR-10, width 256, training loss, 5 seeds, depths to 1,024. Measured, not derived: §1.2 says optimality "implies (under some assumptions)" transfer, and §5 argues it without proof |
| C3 | A 1/L multiplier with unscaled Adam rate shifts the optimum and trains worse on one-layer blocks | moderate | Figure 11 against Figure 10, same setup. Seeds not stated for Figure 11 |
| C4 | Scaling the multiplier without scaling Adam's rate does not transfer | moderate | Figure 10 middle and Figure 12 right |
| C5 | Absolute value maximizes feature diversity among homogeneous nonlinearities and trains better | weak | §8.3: the argument is that its derivative decorrelates gradients. Figure 3 is training loss on CIFAR-10. Nothing tests it in a Transformer |
| C6 | With block depth ≥ 2, `1/√L` scaling linearizes each block, and the result trains worse and does not transfer | moderate | §9.2 derivation of the missing `ΔW²ΔW¹` term; Figures 4–7, 21 on CIFAR-10 |
| C7 | With block depth ≥ 2, no stable, faithful, non-trivial choice of multiplier and per-layer learning rates transfers robustly | weak | §9.3: an argument on a linear model, plus the observation that a reparametrization shifts a heatmap but cannot change its slope. No parametrization other than `1/√L` is run at block depth 2. Later Transformer measurements of a `1/L` multiplier transferring ([LIT-150](../literature.d/LIT-150.md), [LIT-462](../literature.d/LIT-462.md)) bear against the transfer half |
| C8 | On a Megatron Transformer, 1/√L scaling transfers the optimum at the end of training but not mid-run, and is likely brittle | weak | Figures 15–16: one setup, 4B tokens, depths 8–128, width, optimizer and seeds not given |
| C9 | Depth-µP with µP gives "a full width and depth scaling recipe that guarantees" transfer across both | unsupported | §1. No experiment varies width and depth together, and the guarantee rests on C1's heuristic claims |

## Method

Take width to infinity with Tensor Programs, so each vector becomes a
random variable (a ket) and each layer's state is a linear combination of
Gaussian base variables. In the linear case the coefficients form a
tensor indexed by step and two layer indices; rescale layer indices to
`[0, 1]` and coefficients by `√L`, and the depth recursion becomes a set of
integral equations whose solution is the infinite-depth limit (Lemma 4.3,
Proposition 4.4). For the general case, track only two exponents, the
branch multiplier `L^−α` and the update size `L^−γ`, define stability,
faithfulness, non-triviality, feature learning and the feature diversity
exponent, and classify. For block depth 2, expand the block's output and
find which update products survive as `L` grows.

## Concepts

- **Block depth** — the number of weight layers inside one residual
  branch. A Transformer layer is treated as block depth 2 (§10.3)
- **Faithful** — pre-activations stay `Θ(1)`. Different from Yang and
  Littwin's faithfulness, which is about the optimizer's input
- **Feature diversity exponent `κ`** — the largest `κ` such that features
  at depth fractions `λ` and `λ + ε` differ by `Ω(ε^{1−κ})`. `κ = 0` is
  redundant: neighbouring layers compute nearly the same thing
- **ODE scaling** — `(α, γ) = (1, 0)`, a 1/L multiplier whose limit is a
  smooth ODE in depth
- **Layerwise linearization** — each block can be replaced by its
  first-order expansion in its own weight update without changing the
  output as `L → ∞`. Holds for `α ∈ [1/2, 1)` (Claim 7.6); harmless for
  block depth 1, the defect for block depth 2
- **Base depth** — the depth `L₀` at which hyperparameters are tuned. The
  experiments replace `L` by `L/8`

## Connections

The width parametrization assumed throughout is µP from Tensor Programs
IV ([LIT-548](../literature.d/LIT-548.md)), and the transfer question is the one Tensor Programs V
([LIT-148](../literature.d/LIT-148.md)) answered for width. The lazy regime it contrasts with is the
NTK ([LIT-360](../literature.d/LIT-360.md)). Stability at initialization is credited to Hayou et al.'s
Stable ResNet, not in the record. The Transformer runs use Megatron
([LIT-022](../literature.d/LIT-022.md)). The `1/L` alternative is CompleteP's exponent ([LIT-150](../literature.d/LIT-150.md)), which
came two years later and argued for it on Transformers. Zheng et al.
([LIT-462](../literature.d/LIT-462.md)) later derived the same split by block depth, keeping this paper's
`1/√L` for one transformation and taking `1/L` for two, from a spectral
condition rather than Tensor Programs. Bayer et al. ([ARXIV-2309.16620](https://arxiv.org/abs/2309.16620))
address depthwise transfer in residual networks in the same weeks; this
paper does not cite them.

## Recommendations

- **R1** — When using a `1/√L` residual multiplier with Adam, scale the
  hidden learning rate by `1/√L` as well. The multiplier alone shifts the
  optimum. *Topic:* training-optimization. *Status:* experimental.
  *Strength:* moderate (C2, C4), CIFAR-10 MLPs only. *Applies when:* one
  layer per residual branch
- **R2** — Do not use the `1/√L` rule for blocks with two or more layers,
  Transformers included; the paper's own authors withhold the name.
  *Strength:* moderate (C6)
- **R3** — For Transformers, measure the optimal learning rate's trend
  with depth rather than trusting a multiplier-and-rate rule, and check it
  at the end of training, not mid-run. *Strength:* weak (C8). It is the
  paper's advice, from one setup
- **R4** — In one-layer residual blocks, prefer an even nonlinearity such
  as absolute value over ReLU. *Strength:* weak (C5). Untested outside
  CIFAR-10 MLPs

## Bearing on the record

**[SOTA-275](../practices.d/SOTA-275.md) has the right rows and an incomplete first one.** Its table
gives Depth-muP as a residual multiplier `Θ(1/√L)` and nothing else. This
paper's Depth-µP is a multiplier *and* a learning-rate rule: under Adam
the hidden rate is `η/√L` (Table 1, §3.1). The multiplier alone with an
unscaled Adam rate is the `(1/2, 0)` arm, which shifts the optimum in
Figures 10 and 12. A reader who applies the row as written, and follows
[SOTA-276](../practices.d/SOTA-276.md)'s "change nothing else" logic for Adam, gets the arm this paper
shows failing. That is evidence for amending the row, not against the
practice. The paper agrees with [SOTA-275](../practices.d/SOTA-275.md)'s split by branch depth, and says
so before [LIT-462](../literature.d/LIT-462.md) did: Depth-µP is for block depth 1, and its authors
withhold the name from deeper blocks.

**[SOTA-275](../practices.d/SOTA-275.md) says the `k = 1` side is untested, and this paper tested it.**
The practice's Conditions say nobody has shown `k = 1` beating `k ≥ 2` on a
one-transformation architecture. Figures 10 and 11 are that comparison:
on one-layer blocks, Depth-µP holds the optimal learning rate from 64
blocks and the `1/L` multiplier with an unscaled Adam rate, which is the
`k ≥ 2` rule for Adam in [SOTA-276](../practices.d/SOTA-276.md)'s form, shifts it and trains worse. It is
evidence, controlled within one setup, and weak in kind: CIFAR-10, width
256, training loss, input and output layers frozen, MLP blocks with mean
subtraction, no weight decay, and run by the authors of the winning arm.
It is close to [SOTA-275](../practices.d/SOTA-275.md)'s `promote_when` as written, which asks for this
from "another group", and that decision is the practice's to make.

**[SOTA-275](../practices.d/SOTA-275.md)'s summary, "the looser rule measurably fails to transfer on
them", is one paper's measurement.** [LIT-462](../literature.d/LIT-462.md) measured it at 300M tokens
with Muon, Shampoo and Sophia variants. This paper's Megatron sweep, about 4B tokens
a run, found the `1/√L` rule transferring the end-of-run optimum and the
maximum viable rate, while failing mid-run. The authors do not call that a
success, and the setup is under-reported. It runs about thirteen times
longer than the 300M-token sweeps that [SOTA-144](../practices.d/SOTA-144.md) and [SOTA-275](../practices.d/SOTA-275.md) rest on.

**[THEORY-037](../theory.d/THEORY-037.md)'s mechanism was published here first, with the opposite
conclusion.** §9.2 identifies the cross term `ΔW²ΔW¹` that `1/√L` scaling
makes subleading, which is [THEORY-037](../theory.d/THEORY-037.md)'s whole account. §9.3 then argues
that no multiplier-and-rate choice repairs it, and that `α = 1` lacks
feature diversity. That argument is heuristic and was never run at block
depth 2. The later Transformer measurements in [LIT-150](../literature.d/LIT-150.md) and [LIT-462](../literature.d/LIT-462.md) bear
against its transfer half. Its feature-diversity half, whether `1/L`
blocks are redundant, nobody in the record has measured on a Transformer.
This is a contradiction of [THEORY-037](../theory.d/THEORY-037.md) at the level of argument, not of
evidence, and [THEORY-037](../theory.d/THEORY-037.md) should name it among what it does not settle.

**[SOTA-144](../practices.d/SOTA-144.md)'s `promote_when` is right to want end-of-training evidence.**
It asks for a depth sweep long enough to show that the transferred rate
is still right at the end. Figure 16 is a case where the optimum moved
between the middle and the end of a 4B-token run. That is not CompleteP
and does not meet the field. It is evidence that a short sweep can pick a
different optimum than a long one.

**[SOTA-276](../practices.d/SOTA-276.md)** is consistent with this paper and could say why. Its "change
nothing else" for Adam holds because the multiplier is `1/L`: by Claim 7.2
`α + γ = 1`, so `α = 1` gives `γ = 0`. At `α = 1/2` the same optimizer
needs a `1/√L` rate. The collapse to one multiplier is a property of the
exponent as well as of preconditioning.

**Untouched**: [SOTA-143](../practices.d/SOTA-143.md) (width only), [THEORY-076](../theory.d/THEORY-076.md), [THEORY-024](../theory.d/THEORY-024.md). The
absolute-value result has no practice to bear on.

## Limitations

- Transfer is measured on CIFAR-10 MLP resnets of width 256 with input and
  output layers frozen, by training loss. No test loss, no language model
  under Depth-µP, no width-and-depth sweep
- The classification is heuristic outside linear networks, and the linear
  limit assumes existence of its solution
- The theory needs mean subtraction in every block. LayerNorm is one
  experiment
- The Megatron runs omit width, optimizer and seed count, and reach 128
  layers at most
- §9.3's impossibility argument is not tested: no parametrization other
  than `1/√L` is run at block depth 2
- **The arms are labelled inconsistently.** §10.2 says standard
  parametrization is `α = 0, γ = 1`, and footnote 26 says its rate is
  scaled by `L^−1`. Figure 10's caption calls its bottom row standard with
  `α = γ = 0` and its middle row `(1/2, 0)`. Figure 23's caption calls the
  middle row "Standard Parametrization with γ = 1". The text also gives
  depths `2^3` to `2^10` and the caption `2^1` to `2^10`. The reading
  here follows the figure titles, which say `(1/2, 1/2)`, `(1/2, 0)` and
  `(0, 0)`
- Of this note: no plot was inspected, so curve shapes, the 10⁻³
  optimum and the Megatron trends are as the text describes them

## Open questions

- Does Depth-µP transfer on a one-layer-block architecture at language
  model scale, with test loss and unfrozen embeddings?
- Is a `1/L` Transformer redundant in this paper's sense? Measuring the
  feature diversity exponent of a CompleteP model would answer §9.3's
  other half
- In Figure 16, does the mid-run and end-of-run disagreement persist under
  a `1/L` multiplier, at longer budgets?
- Is the slope change of Figure 7 seen under a `1/L` multiplier as well?
  If not, §9.3's "shift but not stretch" argument does not reach CompleteP
