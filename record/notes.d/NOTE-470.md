---
number: 470
status: Read
formerly:
- NOTE-tmp9kqru
paper: 'LIT-929'
title: 'Depthwise Hyperparameter Transfer in Residual Networks: Dynamics and Scaling Limit'
version: 1
date: '2026-12-09'
summary: >-
  µP plus a 1/√L multiplier on each residual branch transfers the learning
  rate across depth where µP alone does not, on CNNs with SGD and ViTs with
  Adam. The runs are vision only, 5 to 20 epochs, ViTs to depth 60, single
  runs judged on train loss. Pre-LN ViTs transferred under plain µP as well.
  The DMFT limit is for SGD, and its own Appendix K.2 says the inner layers
  of a multi-layer branch go lazy. Read in full at arXiv v2, appendix
  included.
---
<!-- pattern-ok-file: retired-citations SOTA-144, SOTA-190, SOTA-275, SOTA-276 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-470: Depthwise Hyperparameter Transfer in Residual Networks: Dynamics and Scaling Limit

Read in full from the arXiv v2 PDF (8 December 2023) as extracted text: six
sections, references and Appendices A to M. v1 is 28 September 2023 and was
not compared. No figure was inspected. Every transfer result is a plot, and
the text gives no optimal learning rate, no loss value at the optimum and no
count of runs, so the transfer claims are recorded here as the captions and
text describe them. The axis labels that survived extraction give the depths
and widths below. One sentence in Appendix A.4 is cut off mid-clause ("For
ViTs, we use a patch size"), so the ViT patch size is unknown.

## Contribution

A rule for transferring µP's hyperparameters across the depth of a residual
network as well as its width: scale every hidden residual branch by `1/√L`
and keep µP's width rules. Tensor Programs VI published the same multiplier
five days later. Automatic Gradient Descent had reached width and depth
transfer earlier on non-residual networks by another route (§5). A shallow, narrow proxy then has the same optimal learning rate
as a deeper, wider network, where under µP alone it does not. The paper backs
this with a dynamical mean-field theory (DMFT) of the joint infinite-width,
infinite-depth limit in which features still learn.

## Key insight

**Transfer follows from a limit.** Two networks share their optimal
hyperparameters when both are close approximations of one limit in which
features and predictions move at a size-independent rate. µP's width
transfer works because it has such a limit (§1, §4). A residual branch
scaled by `1/√L` makes the random part of each layer's contribution add up
like a Brownian motion and the learned part like an integral over "layer
time" `τ = ℓ/L`, so the sum over L layers stays order one as L grows. Depth
then becomes a discretization of a fixed continuous object, as width already
was.

## Assumptions

- **Model** (Equation 1): `h^{ℓ+1} = h^ℓ + β_ℓ W^ℓ φ(h^ℓ)`, output
  `f = (β_L/γ) w·φ(h^L)`, weights `N(0, 1)`. Under the proposed
  parameterization `β_ℓ = 1/√(LN)` for hidden layers, `β_0 = 1/√D`,
  `β_L = 1/√N`, `γ = γ₀√N`, `η = η₀γ₀²N` (Table 1, Equation 3). No term
  in the learning rate depends on L
- **One weight matrix per residual branch, no normalization** in the main
  theory. Multi-layer branches are treated in Appendix K.2 and come out
  differently (below). LayerNorm is listed as an extension in Appendix K
  and is never analyzed
- **SGD or gradient flow.** Momentum (K.5), weight decay (L) and discrete
  steps (K.4) are added. Adam is not analyzed, only run
- **Training time and dataset size are O(1).** Joint limits in which steps
  or data grow with N or L are excluded (§6)
- **Physics-level rigour.** "Our results are derived at the level of rigor
  of physics, rather than formal proof" (§6). Commutation of the width and
  depth limits during training (Appendix F) is argued, not proved
- **Experiments**: batch size 64 by default (A.4), but 128 for the ImageNet
  ResNet (B.6) and 32 for the convergence runs (Figure 5). Data
  augmentation always on. Untuned hyperparameters at `β = γ₀ = σ = 1`.
  The µP package's readout layer and optimizers

## Key results

- **µP does not transfer across depth** (Figure 1a, Figure B.2; CIFAR-10,
  one-conv residual CNN, no normalization, SGD, 20 epochs): the optimum
  moves with depth, and all depth-30 runs under µP diverged. Standard
  parameterization fails with or without the multiplier (Figure B.2)
- **µP + 1/√L transfers across depth and width** (Figure 1b): depths 6 to
  30, widths 128 and 1024 in the legend, same network and budget
- **With normalization** (Figure 2, B.4, B.5; ResNet-18-type, two convs per
  block): BatchNorm or LayerNorm "slightly" improves plain µP's consistency
  across depth, and 1/√L is "much more reliable". Depths 18, 26, 34 and
  widths 512, 1024, 2048 in B.4 and B.5. Figure 2's depth scale runs to 318,
  uses `β = 3/√L`, and drops every run with loss above 0.5 "for visual
  clarity"
- **ImageNet ResNet** (Figure B.6): ResNet-18 with no normalization, depths
  18 to 42, 5 epochs, SGD with momentum 0.9. The optimum is "preserved
  across depths"
- **ViTs with µP Adam** (Figure 3, Tiny ImageNet, 20 epochs, train
  accuracy): depths 12, 18, 24, 36 and 60. Transfer holds for 1/√L without
  LayerNorm (3a), 1/√L with Pre-LN (3b), and **Pre-LN without 1/√L (3c)**.
  The text's distinction is that 1/√L models improve with depth where Pre-LN
  "saturates". With cosine decay over 100 epochs (3d) the legend shows
  widths 256 and 320. ImageNet ViTs without LayerNorm at depths 12 to 24
  are shown after 10 epochs (3e, 3f)
- **Other hyperparameters** (Figure 4, B.8, CIFAR-10): momentum 0.2 to 0.9
  and γ₀ 0 to 1 at depths 6 to 30, and weight decay 10⁻⁵ to 10⁻¹ at depths
  3 to 12. The claim is consistency of the loss curves across depth,
  "especially at the beginning of training"
- **Early selection** (Figure B.3): the optimal learning rate is fixed after
  a few epochs, on the CNN and on the ViT
- **Depth-width trade-off** (Figure B.1): CIFAR-10 CNN "up to almost a
  billion parameters", fixed learning rate 0.046, 20 epochs. Depth 12 is
  Pareto-optimal over the range trained, and a power-law fit extrapolates an
  optimal depth of 30 at very large width
- **Convergence to the limit** (Figure 5, B.7; 250 SGD steps, CIFAR-10, 15
  initializations): measured against a proxy, the ensemble of `N = 512,
  L = 128` networks. Error is width-limited at small N and falls as
  `O(1/L)` at large N. Ensembling logits makes it fall faster, consistent
  with the `O(L⁻²)` the theory gives the mean predictor
- **Theory**: Proposition 1, the infinite-width, infinite-depth DMFT
  (Equation 5, full form in E.7); Proposition 2, the lazy `γ₀ → 0` limit
  as ODEs in layer time, whose NTK converges at `O(L⁻²)` in square error
  (Figure 6); a closed form for deep linear networks after one step
  (Equation 7), matched by width-1000 networks at depth about 100
  (Figure 7); finite-width fluctuations of the NTK and predictor that do not
  grow with L (Appendix H)
- **Appendix M**: a multiplier `L^(−α)` is stable for any `α ≥ 1/2` with
  SGD learning rate `η = η₀γ₀²L^{2α−1}N`. On residual networks with four
  layers per block and zero-initialized block outputs, α = 1 and α = 1/2
  both transfer "approximately", with runs at the same learning rates
  diverging at large depth. α = 1 improves monotonically with depth, and
  α = 1/2 "shows the opposite at early time". Depths 2 to 128, 20,000
  steps. The dataset and optimizer of this experiment are not stated

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | µP without depth scaling does not transfer the learning rate across depth in residual networks | moderate | Figure 1a, B.2: one normalization-free CNN, CIFAR-10, 20 epochs, single runs. Normalization narrows the gap (Figure 2, B.4) and Pre-LN ViTs transfer without it (Figure 3c) |
| C2 | µP plus a 1/√L branch multiplier transfers the learning rate across depth and width | moderate | Figures 1b, 2, 3, B.4 to B.6: CNNs and ViTs, two datasets plus Tiny ImageNet, depths up to 60 for ViTs, 5 to 20 epochs. Train metrics, no seeds or error bars, transfer judged by eye |
| C3 | The multiplier transfers better than normalization layers do | weak | Figure 2, B.4, B.5 for ResNets. For ViTs the Pre-LN baseline also transfers (3c), and the stated difference is in depth improvement, not transfer |
| C4 | Momentum, weight decay, γ₀ and learning-rate schedules also transfer | weak | Figures 3d, 4, B.8: loss curves at two to four depths on CIFAR-10 or Tiny ImageNet |
| C5 | The parameterization has a well-defined feature-learning limit as N, L → ∞, and width and depth limits commute | moderate as derivation, not proved | Appendices D to F, physics-level. Holds for one layer per branch. With K ≥ 2 layers per branch the inner weights are effectively static in the limit (K.2) |
| C6 | Finite networks approach the limit at O(1/L) for large enough N | moderate | Figures 5, B.7 with 15 seeds, against a finite proxy, 250 steps, widths to 512 and depths to 128 |
| C7 | Scaling width and depth together improves performance monotonically under this parameterization | weak, and contradicted in the appendix | Footnote 2 ("empirically seems to hold"). Figure B.1 prefers intermediate depth 9 to 12 at fixed parameters, and Figure M.1 shows α = 1/2 not improving with depth at early time |
| C8 | The depth exponent α = 1 improves with depth where α = 1/2 does not, for multi-layer branches | weak | Figure M.1 only: one model, unstated data and optimizer, zero-initialized branch outputs |

## Method

Take a µP network and put a factor `1/√L` on the output of every hidden
residual branch, with L the number of layers or blocks. In the simplified
CNN the total layer count including the three downsampling convolutions is
used, which the paper says does not affect the limit (A.1). For ViTs, every
attention and MLP branch is scaled, attention logits use `1/d_head` instead
of `1/√d_head`, queries start at zero, and the other weights at standard
deviation `1/√N` (A.3). The learning rate is set by µP and not changed with
depth for SGD. For Adam the paper uses the µP package's Adam and does not
say whether anything depends on L.

The analysis tracks two kernels per layer, the feature kernel `Φ^ℓ` and the
gradient kernel `G^ℓ`. At infinite width these concentrate and each neuron's
preactivation is an independent draw from a single-site process determined
by them. Taking L → ∞ with `τ = ℓ/L` turns the layer recursion into a
stochastic integral equation in τ, with a Brownian term from the random
initial weights and a drift from learning (Equation 5).

## Concepts

- **Layer time** — `τ = ℓ/L ∈ [0, 1]`, the continuous depth coordinate of
  the limit
- **Feature learning rate γ₀** — the constant in `γ = γ₀√N` that sets how
  far features move. γ₀ → 0 is the lazy, kernel limit
- **ODE and SDE scalings** (Appendix M) — `α = 1` and `α = 1/2` in the
  branch multiplier `L^(−α)`. Under α = 1/2 the initial-weight contribution
  accumulates like Brownian motion, and under α = 1 it vanishes
- **f≈∞,∞** — the proxy for the limit: an ensemble average over
  initializations of N = 512, L = 128 networks

## Connections

It is the depth step after µP and µTransfer ([LIT-148](../literature.d/LIT-148.md)). The 1/√L
multiplier itself comes from signal-propagation work at initialization,
Stable ResNet and Hayou and Yang, none in the record. Tensor Programs VI
(Yang et al., arXiv 2310.02244, filed separately) proposed the same
multiplier for depth transfer five days later, as Depth-µP. CompleteP
([LIT-150](../literature.d/LIT-150.md)), by a group containing all five authors here, is the α = 1
rule that Appendix M tries. Zheng et al. ([LIT-462](../literature.d/LIT-462.md)) recover the 1/√L rule
as the case of a one-transformation residual branch and CompleteP as two or
more. This paper's Appendix K.2 reaches by DMFT the deficiency that
[THEORY-037](../theory.d/THEORY-037.md) explains with a cross term. The
zero-initialized block outputs of Appendix M follow ReZero ([LIT-047](../literature.d/LIT-047.md)).

## Recommendations

- **R1** — To transfer a tuned learning rate from a shallow µP proxy to a
  deeper residual network, scale each residual branch by a depth-dependent
  multiplier rather than relying on µP alone. *Topic:*
  training-optimization. *Status:* experimental. *Strength:* moderate for
  the direction, weak for the exponent (C1, C2). *Applies when:* residual
  networks, depths up to tens of layers, short training. Already covered by
  [SOTA-144](../practices.d/SOTA-144.md), which picks a different exponent
- **R2** — Select the learning rate after a few epochs of the proxy rather
  than a full run. *Strength:* weak (Figure B.3, two settings by eye)
- **R3** — Do not take transfer under normalization as evidence that depth
  scaling is unnecessary. It can hold at moderate depth and stop as depth
  grows. *Strength:* weak (C3, Figure 3c against Figure 2)

## Bearing on the record

**[SOTA-144](../practices.d/SOTA-144.md) (CompleteP): evidence for its premise, not independent of its
source, and an early sight of its exponent.** C1 is a measurement of the
sentence [SOTA-144](../practices.d/SOTA-144.md) opens with, that µP "across depth, as commonly used"
does not transfer. Figure M.1 compared α = 1 with α = 1/2 two years before
[LIT-150](../literature.d/LIT-150.md) and found only α = 1 improving with depth. It is one figure with
an unstated setup. All five authors are [LIT-150](../literature.d/LIT-150.md)'s authors, so it adds
nothing to the independence question [SOTA-144](../practices.d/SOTA-144.md)'s `consensus_note` tracks.
Nothing here bears on its token-budget `promote_when`. Every run is 20
epochs or less.

**[SOTA-275](../practices.d/SOTA-275.md): partial contradiction of its summary at the depths it was
tested.** [SOTA-275](../practices.d/SOTA-275.md) says the `α = Θ(1/√L)` rule "measurably fails to
transfer" on Transformers and that applying it to a multi-transformation
branch "is a mismatch rather than a conservative choice". This paper applied
exactly that rule to ViTs, whose attention and MLP branches hold more than
one transformation, and to two-conv ResNet-18 blocks. The learning rate
transferred across depths 12 to 60 (Figure 3) and 18 to 42 (Figure B.6).
The conditions differ from [LIT-462](../literature.d/LIT-462.md)'s on every axis: vision not language,
Adam not Muon, Shampoo or Sophia, depth at most 60 not 256, train accuracy
after 20 epochs not LM loss. So this does not refute [LIT-462](../literature.d/LIT-462.md)'s sweep. It does
show the failure is not general to Transformers. And the paper's own
Appendix K.2 agrees with the mechanism [SOTA-275](../practices.d/SOTA-275.md) relies on, by a different
route: under 1/√L the inner layers of a multi-layer branch stop learning in
the limit. Its prediction is lazy inner layers, not a drifting optimum. On
[SOTA-275](../practices.d/SOTA-275.md)'s `promote_when`, Figure 1b is a second group's sweep on a
one-transformation branch in which the `k = 1` rule transfers. It has no
`k ≥ 2` arm on that architecture, so the field is not met.

**[THEORY-037](../theory.d/THEORY-037.md): evidence for the deficiency, contradiction of one
prediction.** Appendix K.2 is an independent derivation, by DMFT, that a
multi-layer branch under 1/√L behaves differently from a one-layer branch.
That is the structural claim [THEORY-037](../theory.d/THEORY-037.md) makes. Its stated falsifiable
prediction, that "the `k = 1` rule should fail to transfer" on such
branches, held in [LIT-462](../literature.d/LIT-462.md)'s LM sweep and did not show at ViT depths up
to 60 here.

**[SOTA-276](../practices.d/SOTA-276.md): evidence for its SGD exception.** Appendix M gives SGD's
learning rate as `η₀γ₀²L^{2α−1}N`. At α = 1/2 no depth factor is needed,
and at α = 1 the rate grows linearly in L. That is the "additional
α-dependent rescaling" [SOTA-276](../practices.d/SOTA-276.md) says SGD needs, in closed form, two years
before [LIT-462](../literature.d/LIT-462.md) and from another group. For Adam the paper is silent,
so it neither tests nor contradicts [SOTA-276](../practices.d/SOTA-276.md)'s claim that a normalized
optimizer needs no change beyond the multiplier.

**[SOTA-143](../practices.d/SOTA-143.md): its Conditions are incomplete.** They say depth is "not covered
by the original result" and name [LIT-150](../literature.d/LIT-150.md) as the extension. The first
extension was this paper and Tensor Programs VI in 2023, with the 1/√L
multiplier. The "Sequence and variations" chain goes from µP to CompleteP
with no 1/√L step between.

**[SOTA-051](../practices.d/SOTA-051.md) and [SOTA-052](../practices.d/SOTA-052.md): a qualification.** Both treat depth scaling as a
question of what reaches the residual stream at initialization. Appendix M
notes that "even with zero initialization of the branch readout, the
parameterization (the depth-scaling exponent α) still makes a difference in
the dynamics". A zero-initialized branch does not settle the depth exponent.
One figure. Not filed.

**[SOTA-190](../practices.d/SOTA-190.md) (increase depth first): not evidence.** Figure B.1's preferred
depth of 9 to 12 is a CIFAR-10 CNN at a fixed 20 epochs and fixed learning
rate, and the extrapolated 30 is a power-law fit. The authors expect the
answer to move with training length and dataset.

No adoption is reported here. It is a method paper with its own
measurements, and those are evidence, single-run and short.

## Limitations

- No transfer plot has seeds, error bars, a count of runs or a stated
  optimum. The only replicated experiment is the convergence test (15
  initializations), which is not a transfer test
- Transfer is judged on train loss or train accuracy. No held-out metric
  appears in any transfer figure
- 5 to 20 epochs throughout, with a 100-epoch cosine schedule in Figure 3d
  as the exception. The authors give compute as the reason (§6)
- Vision only. The introduction's "residual architectures (including
  ResNets and transformers)" means ViTs. No language model
- Depths stop at 60 for ViTs and 42 for the ImageNet ResNet. Figure 2's
  scale reaches 318 for the BatchNorm ResNet on CIFAR-10
- Theory for SGD and one layer per branch. Adam is run on ViTs without
  derivation and without saying whether the learning rate was scaled with
  depth. LayerNorm is listed as an extension and not analyzed
- The ViT result does not isolate the multiplier: Pre-LN under plain µP
  also transferred
- Inconsistencies in the text: Figure B.3's caption says epochs 3 and 5,
  the text 3 and 9. Batch size is 64 "across all the experiments" and 128
  and 32 in two of them. The A.4 sentence on ViT patch size is cut off
- Of this note: no figure was inspected, and v1 was not compared

## Open questions

- Does the 1/√L rule's transfer on ViTs survive past depth 60, and with
  longer training? [LIT-462](../literature.d/LIT-462.md)'s drifting optimum appears at depths up to
  256 in LMs
- Was the Adam learning rate scaled with depth in the ViT runs? Tensor
  Programs VI's Depth-µP scales it by `1/√L` for Adam. If it was not, Figure
  3 is a different rule from the one published under that name
- On a one-transformation branch, does α = 1 transfer as well as α = 1/2?
  That is [SOTA-275](../practices.d/SOTA-275.md)'s untested side, and this paper's CNN is the natural
  testbed
- Is the advantage of 1/√L over Pre-LN at depth 60 a transfer effect or
  only a depth-improvement effect?
