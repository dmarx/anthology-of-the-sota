---
status: Active
title: 'Depthwise Hyperparameter Transfer in Residual Networks: Dynamics and Scaling Limit'
version: 1
tags:
- training-optimization
- model-stability
- model-architecture
- analysis-and-evaluation
date: '2026-12-09'
published: '2023-09-28'
arxiv: '2309.16620'
first_author: 'Bordelon'
keywords:
- 'mup'
- 'depth-scaling'
- 'hyperparameter-transfer'
- 'residual-multiplier'
- 'dynamical-mean-field-theory'
- 'infinite-depth-limit'
- 'resnet'
- 'vision-transformer'
implementations: []
# Adds a 1/√L residual-branch multiplier to µP so that the width transfer
# of Tensor Programs V also holds across depth.
extends:
- LIT-148
summary: >-
  Bordelon et al. (2023), [ARXIV-2309.16620](https://arxiv.org/abs/2309.16620). µP plus a 1/√L multiplier on
  every residual branch, so the learning rate tuned on a shallow network
  stays optimal on a deeper one. Measured on vision only: one-conv and
  ResNet-18-type CNNs on CIFAR-10 and ImageNet with SGD, and ViTs with Adam
  on Tiny ImageNet and ImageNet, at depths up to 60 for ViTs and widths up to
  2048, for 5 to 20 epochs, against plain µP and standard
  parameterization. Transfer is read off train loss or train
  accuracy, with no seeds or error bars. Pre-LN ViTs under plain µP
  transferred too. The theory is a physics-level DMFT limit for SGD, and by
  its own appendix the inner layers of a multi-layer branch stop learning
  features in that limit. No language model is trained.
---
<!-- inactive-ok-file: SOTA-tmp5ognk — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpre8ky: Depthwise Hyperparameter Transfer in Residual Networks: Dynamics and Scaling Limit

Bordelon, Noci, Li, Hanin and Pehlevan (2023), Harvard, ETH Zürich and
Princeton, [ARXIV-2309.16620](https://arxiv.org/abs/2309.16620), submitted 28 September 2023. Read at v2
(8 December 2023). The five authors are five of the nine authors of
CompleteP two years later.

## Key takeaways

- **The parameterization** (Equation 1, Table 1): µP's width rules
  (output scale `γ = γ₀√N`, learning rate `η = η₀γ₀²N`) plus a branch
  multiplier `1/√(LN)` on every hidden residual branch. Nothing in the
  learning rate depends on depth. The theory's model has no normalization
  layers
- **µP alone does not transfer across depth** (Figure 1a, Figure B.2):
  on the one-conv residual CNN with no normalization, on CIFAR-10 after 20
  epochs of SGD, the optimal learning rate moves with depth, and every
  depth-30 run under µP diverged. Standard parameterization does not
  transfer either
- **With the 1/√L multiplier it does** (Figure 1b): the same network, depths
  6 to 30 and widths 128 to 1024, shares one optimal learning rate. Also
  shown for ResNet-18-type networks with BatchNorm or LayerNorm at depths
  18, 26 and 34 and widths 512 to 2048 (Figures B.4, B.5), and with
  BatchNorm in Figure 2, whose depth scale runs to 318. The Figure 2 runs
  use `3/√L` rather than `1/√L`, and drop every run above a loss of 0.5.
  Normalization makes plain µP transfer better but less reliably than the
  multiplier A normalization-free ResNet-18 trained 5
  epochs on ImageNet transfers across depths 18 to 42 (Figure B.6)
- **Vision Transformers, with Adam** (Figure 3): Pre-LN ViTs with every
  branch scaled by 1/√L, µP-adapted (1/d attention scaling, zero-initialized
  queries), depths 12 to 60, 20 epochs of Tiny ImageNet, with and without
  LayerNorm. The learning rate transfers. **So does the Pre-LN ViT under
  plain µP with no depth multiplier** (Figure 3c). The difference the paper
  reports is that the 1/√L models keep improving with depth where Pre-LN
  saturates. ImageNet ViTs at depths 12 to 24 are shown after 10 epochs
- **Other hyperparameters** (Figures 4, B.8): momentum, weight decay and the
  feature-learning scale γ₀ give similar loss curves across depths 3 to 30
  on CIFAR-10. Warm-up and cosine decay transfer on ViTs (Figure 3d)
- **The optimum is visible early** (Figure B.3): the best learning rate can
  be picked after a few epochs, on the CIFAR CNN and on the ViT
- **The limit** (Proposition 1, Appendices D to F): a dynamical mean-field
  theory in which layer index becomes a continuous "layer time" in [0, 1].
  Features keep learning at infinite width and depth, the two limits appear
  to commute, and a finite network approaches the limit at `O(1/L)` once
  width is large enough. Solvable in closed form for the lazy limit and for
  deep linear networks. The paper calls the derivation "the level of rigor of
  physics, rather than formal proof"
- **Convergence is measured against a proxy** (Figures 5, B.7): output
  error against an ensemble of `N = 512, L = 128` networks, 15
  initializations, 250 SGD steps on CIFAR-10. These are the only
  experiments in the paper with repeated seeds. The error is bottlenecked by
  width at small N and falls like `1/L` at large N
- **The exponent is a family** (Appendix M): a branch multiplier `L^(−α)`
  is stable for any `α ≥ 1/2` if SGD's learning rate is scaled by
  `L^(2α−1)`. Figure M.1 runs α = 1 and α = 1/2 on residual networks with
  four layers per block and zero-initialized block outputs. Both transfer
  "approximately", and only α = 1 improves monotonically with depth. That
  is the parameterization CompleteP later adopted

## Standing in the anthology

**The paper that put the 1/√L branch multiplier into µP, from the group
that later wrote CompleteP.** It extends Tensor Programs V ([LIT-148](LIT-148.md)),
whose µTransfer this keeps unchanged for width and carries to depth with one
extra factor. It is the earliest depth extension in the record. Yang et al.'s
Tensor Programs VI (arXiv 2310.02244, filed separately) proposed the same
multiplier five days later. Dey et al.'s CompleteP ([LIT-150](LIT-150.md)),
whose author list includes all five of this paper's authors, moved the
exponent from 1/2 to 1, and Appendix M here already runs that exponent and
finds it the one that keeps improving with depth. Zheng et al.
([LIT-462](LIT-462.md)) treat the 1/√L rule as the case of a residual branch that
holds one transformation.

**What it measures is vision, short and single-run** ([DP-005](../../docs/design-principles.md#dp-5), [DP-010](../../docs/design-principles.md#dp-10)). The
abstract's "transfer of optimal hyperparameters across width and depth" is
measured on CNNs and ViTs for 5 to 20 epochs. Most panels report train loss
or train accuracy, with no seeds, error bars or held-out metric. The
introduction counts "transformers" among the architectures. The only
transformers are ViTs. The theory is for SGD and gradient flow, and Adam is
tested empirically on ViTs without derivation. The paper does not say
whether the ViT learning rate was rescaled with depth.

**The result on transformers does not separate the rule from its absence.**
Pre-LN ViTs transfer under plain µP (Figure 3c). On that evidence, at depths
up to 60 the 1/√L multiplier buys continued improvement with depth, not
transfer. That matches what [LIT-462](LIT-462.md)'s §5.4 reports for LayerNorm
masking the problem in language models.

**The paper's own appendix names the deficiency CompleteP fixed.** With more
than one layer on a residual branch, the inner layers' gradients decorrelate
across the branch and their weights behave "as if ... static" in the limit
(Appendix K.2). A ViT's attention and MLP branches, and ResNet-18's two-conv
blocks, are that case. The abstract's "feature learning joint infinite-width
and infinite-depth limit" holds in full only for one transformation per
branch. Read in full: [NOTE-tmp9kqru](../notes.d/NOTE-tmp9kqru.md).

**Its Appendix B.2 contests [SOTA-tmp5ognk](../practices.d/SOTA-tmp5ognk.md).** The record's practice is to
judge a transferred learning rate at the end of training, on [LIT-tmpskozh](LIT-tmpskozh.md)'s
Megatron sweep, where the optimum moved late; this paper's Figure B.3 is the
contrary reading, an optimum fixed after a few epochs on a CIFAR-10 CNN and
a Tiny ImageNet ViT.
