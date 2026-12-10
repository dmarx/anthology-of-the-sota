---
status: Active
title: 'Tensor Programs VI: Feature Learning in Infinite-Depth Neural Networks'
version: 1
tags:
- training-optimization
- model-stability
- model-architecture
- analysis-and-evaluation
date: '2026-12-09'
published: '2023-10-03'
arxiv: '2310.02244'
first_author: 'Yang'
keywords:
- 'depth-mup'
- 'tensor-programs'
- 'infinite-depth-limit'
- 'hyperparameter-transfer'
- 'residual-multiplier'
- 'feature-diversity'
- 'block-depth'
- 'mup'
implementations: []
extends:
- LIT-548
- LIT-148
summary: >-
  Yang, Yu, Zhu and Hayou (2023), [ARXIV-2310.02244](https://arxiv.org/abs/2310.02244). Depth-µP: a 1/√L residual
  multiplier and, under Adam, a 1/√L hidden learning rate, argued to be the
  one depth parametrization that is stable, learns features and keeps
  adjacent layers diverse when each residual block holds one layer. The
  classification is heuristic outside linear networks. Transfer is measured
  only on CIFAR-10 MLP resnets of width 256, by training loss, 5 seeds: the
  optimal learning rate holds from 64 to 1,024 blocks. For block depth 2,
  where the paper puts Transformers, it argues no parametrization of
  multiplier and learning rate transfers robustly. Its Megatron sweep
  (8–128 layers, about 4B tokens) transfers only at the end of training.
---
<!-- inactive-ok-file: SOTA-144, SOTA-275, SOTA-tmp5ognk, SOTA-tmpchid7 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpskozh: Tensor Programs VI: Feature Learning in Infinite-Depth Neural Networks

Yang, Yu, Zhu and Hayou (2023), xAI, Princeton, Nvidia and the Simons
Institute, [ARXIV-2310.02244](https://arxiv.org/abs/2310.02244), submitted 3 October 2023. The paper that
named Depth-µP, sixth in the Tensor Programs series. Read in full: [NOTE-tmpzbrxn](../notes.d/NOTE-tmpzbrxn.md).

## Key takeaways

- **Depth-µP is two rules, not one** (Table 1, §1). Each residual branch
  is multiplied by `a/√L`, and each hidden weight's update is made
  `Θ(1/√L)`. Under SGD that needs no learning-rate change, because the
  gradient already carries the multiplier. Under Adam, which divides the
  gradient's scale out, the hidden learning rate must be `η/√L`. Applying
  the multiplier alone with Adam is a different parametrization, and the
  paper shows it failing (below)
- **A classification, in two exponents** (§7). With branch multiplier
  `L^−α` and update size `L^−γ`: stable at initialization iff `α ≥ 1/2`;
  stable and non-trivial in training iff `α + γ = 1`; faithful iff
  `α ∈ [1/2, 1]`; and for `α ∈ (1/2, 1]` adjacent layers become
  redundant, their features changing smoothly with depth like an ODE.
  Only `α = γ = 1/2` keeps a feature diversity exponent of 1/2. The paper
  states these as "claims" with heuristic proofs, made rigorous only for
  linear networks (§7 remark, Appendices D and F.4)
- **The setting is narrow.** One linear layer and a nonlinearity per block,
  biasless, with mean subtraction after the nonlinearity, width taken to
  infinity before depth, and µP in width throughout (§6.3)
- **Transfer is measured, at small scale** (§10.2, Figure 10). CIFAR-10,
  width 256, Adam, batch 64, 50 epochs, base depth 8, depths 8 to 1,024,
  input and output layers frozen, 5 seeds, and *training* log-loss
  averaged over 1,000-step slices. Under Depth-µP the optimal learning
  rate settles near 10⁻³ from 64 blocks on and loss keeps falling with
  depth. With the multiplier alone (`γ = 0`) the optimum shifts
  "significantly"; with no depth scaling it shifts more, and very deep
  models degrade even at their best rate. The block multiplier `a`
  transfers too (Figure 13). Width is never varied in these sweeps
- **The 1/L multiplier is tested on one-layer blocks and loses** (§10.2,
  Figure 11). `(α, γ) = (1, 0)`, which the paper calls the ODE scaling, is
  a 1/L multiplier with an unscaled Adam rate. Its optimal learning rate
  rises with depth, and its training loss is worse than Depth-µP's.
  Figures 17 and 18 measure its feature diversity exponent falling toward 0
  as depth grows to 8,192, while Depth-µP's stays near 1/2
- **Block depth 2 breaks it, by the paper's own account** (§9). With two
  layers per block, the `1/√L` scaling keeps each block in a kernel regime:
  the product of the two layers' updates, `ΔW²ΔW¹`, is subleading, so they
  interact additively. Measured on CIFAR-10: block depth 2 trains worse
  than block depth 1 at equal parameter count (Figures 4 and 5), the
  optimum shifts with depth (Figures 6 and 21), and the optimal
  learning-rate–multiplier contour turns from slope −2 at 2 blocks to −1
  at 1,024 (Figure 7). The paper then argues, without an experiment, that
  no stable, faithful, non-trivial choice of multiplier and per-layer
  learning rates avoids this. It withholds the name Depth-µP from block
  depth ≥ 2 "because this parametrization is no longer optimal"
- **Transformers are block depth 2 and the paper says so** (§10.3). Megatron
  on Common Crawl, 8 to 128 layers, 3,900 steps, sequence 4,096, batch 256,
  about 4B tokens a run. Width, optimizer and seed count are not given,
  and the parametrization is described only as "the 1/√L scaling".
  Plotted against the raw learning rate, the optimum is depth-invariant
  mid-training and moves like `1/√L` at the end, so the Depth-µP
  learning-rate rule transfers only the end-of-run optimum (Figure 16). Deeper models are
  worse early and better late (Figure 15). Loss is insensitive to the
  multiplier `a` (Figure 14). The authors' conclusion is that 1/√L "is
  likely to be brittle", and that measuring the optimal learning rate's
  scaling trend empirically "can be a practically more robust way"
- **Absolute value beats ReLU in one-layer blocks** (§8.3, Figure 3).
  Its derivative is a sign, which decorrelates neighbouring blocks'
  gradients. Training loss on CIFAR-10, and the feature diversity
  measurement of Figure 19 agrees. Pre-nonlinearity blocks, `W φ(x)`,
  transfer under Depth-µP but stop improving past 8 layers (Figure 2)

## Standing in the anthology

**Filed as the origin of the `k = 1` row of a rule the record already
holds.** [SOTA-275](../practices.d/SOTA-275.md) picks the depth parametrization from how many
transformations a residual branch holds, and calls the one-transformation
case Depth-muP, citing it only through Zheng et al.'s re-derivation
[LIT-462](LIT-462.md). This is where that name and that case come from. It
extends µP, introduced in Tensor Programs IV [LIT-548](LIT-548.md) as the width
parametrization that keeps every layer learning features. Its whole
analysis assumes that width scaling and then adds depth. It extends Tensor
Programs V [LIT-148](LIT-148.md) by asking for depth the question that paper
answered for width, whether a small model's tuned learning rate is right
for a large one. Its answer is yes for one-layer blocks and no robust
answer for deeper ones.

**What it shows about the alternative the record recommends.** CompleteP
[LIT-150](LIT-150.md), filed as [SOTA-144](../practices.d/SOTA-144.md), sets the multiplier to `1/L` with an
unscaled Adam rate. In the two exponents this paper tracks, that is its
`(α, γ) = (1, 0)`; CompleteP's other adjustments are not in it. Here,
on one-layer blocks, it shifts the optimal learning rate and trains worse
than Depth-µP, which is the half of [SOTA-275](../practices.d/SOTA-275.md)'s prediction that practice
says nobody has tested. The scale is CIFAR-10 at width 256, the measure
is training loss, and the authors are Depth-µP's. For two-layer blocks the
paper never runs `1/L`. Its §9.2 identifies the same `ΔW²ΔW¹` cross term
that [THEORY-037](../theory.d/THEORY-037.md) builds its account on, and then argues the opposite
conclusion: that `α = 1` lacks feature diversity and that no parametrization
of multiplier and learning rate transfers robustly. That is an argument.
The measurements that later contradict its transfer half, CompleteP's and
Zheng et al.'s, are newer and were run on Transformers. Bayer et al.
([ARXIV-2309.16620](https://arxiv.org/abs/2309.16620)), posted the week before, take up the same depth
question and are not compared here.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Show empirically it admits
depthwise hyperparameter transfer" means training loss on CIFAR-10 with
frozen input and output layers. The introduction's "a full width and depth
scaling recipe that guarantees maximal feature learning and hyperparameter
transfer across width and depth" rests on claims proved only for linear
networks, and on no experiment that varies width and depth together. The
Transformer result the abstract calls "fundamental limitations" includes a
1/√L rule that transferred at the end of a 4B-token run. The labels of the
comparison arms also disagree with one another (see the reading note).

**Its Megatron sweep is the source of [SOTA-tmp5ognk](../practices.d/SOTA-tmp5ognk.md)**, which takes from
Figures 15 and 16 that a depth-transfer optimum read a third of the way
through a run was not the one at its end, and files the instruction to
judge transfer at the end of training as contested by [LIT-tmpre8ky](LIT-tmpre8ky.md).

**Its §8.3 is the source of [SOTA-tmpchid7](../practices.d/SOTA-tmpchid7.md)**, filed `Deferred`: the absolute
value in place of ReLU in one-layer residual blocks, on the strength of
Figure 3's lower training loss on CIFAR-10 at every depth from 4 to 1,024
blocks.
