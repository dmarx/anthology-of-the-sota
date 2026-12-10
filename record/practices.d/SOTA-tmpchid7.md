---
status: Deferred
promote_when: >-
  A held-out comparison, not training loss: the absolute value (or another
  even nonlinearity) against ReLU in a deep residual network with one layer
  per block, each tuned for its own learning rate, from a group other than
  the Tensor Programs authors, on a task beyond CIFAR-10. Promotion past
  that would need the same in an architecture somebody trains, which means
  showing it survives two-layer blocks, which the source never tests. What
  would not count: more feature-diversity plots, or the argument in §8.3
  restated.
consensus: unreplicated
consensus_note: >-
  One group, one figure (LIT-tmpskozh, Figure 3), on CIFAR-10 MLP resnets
  by training loss. Nobody in the record has repeated it or argued against
  it, and no model in the record uses an even nonlinearity in its residual
  blocks.
title: 'In a residual network with one layer per block, use an even nonlinearity such as the absolute value rather than ReLU'
version: 1
tags:
- model-architecture
- training-optimization
date: '2026-12-10'
source:
# LIT-tmpskozh (Tensor Programs VI) gives the argument (§8.3), the training
# loss comparison (Figure 3) and the feature-diversity measurement that
# agrees with it (Figure 19).
- LIT-tmpskozh
introduced_by:
- LIT-tmpskozh
implementations: []
summary: >-
  Yang et al. (2023), [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md), §8.3. Under Depth-µP the gradient
  through a block is multiplied by the nonlinearity's derivative, and a
  sign derivative decorrelates neighbouring blocks best, so an even
  nonlinearity keeps adjacent layers learning different features. On
  CIFAR-10 MLP resnets with one layer per block, the absolute value reached
  lower training loss than ReLU at every depth from 4 to 1,024 blocks.
  Training loss only, one task, block depth 1.
---
<!-- inactive-ok-file: SOTA-275 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpchid7: In a residual network with one layer per block, use an even nonlinearity such as the absolute value rather than ReLU

## What to do

In a deep residual network whose blocks hold one linear layer and a
nonlinearity, `x + a/√L · W φ(x)` style under Depth-µP, use φ(x) = |x|, or
another even function, in place of ReLU. Keep the nonlinearity after the
linear layer: the same paper's pre-nonlinearity block, `W φ(x)`, stopped
improving past 8 layers.

This is a narrow instruction. A Transformer block holds two layers on each
branch, and the paper's argument and experiment are for one.

## Why

**The argument.** In [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md)'s Depth-µP limit, the gradient into
block l is the incoming gradient multiplied elementwise by φ′(h_l), and
h_l is close to a zero-mean Gaussian nearly independent of the other
blocks' pre-activations (§8.3). ReLU's derivative is 0 or 1 with half
probability each, which decorrelates neighbouring blocks' gradients
partly. A derivative equal to the sign decorrelates them completely, which
the paper argues maximises feature diversity among positively
1-homogeneous nonlinearities. "In general, in lieu of absolute value, any
even nonlinearity would suffice."

**The measurement.** Figure 3 of [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md) trains MLP resnets with one
layer per block on CIFAR-10 with Adam under Depth-µP, in the setup of its
Figure 10 (width 256, batch 64, 50 epochs; Figure 10 averages 5 seeds,
and Figure 3 does not say whether it does), and plots the minimum
training log-loss over learning rate and block multiplier against depth.
Read approximately from the plot, the absolute value and ReLU are level at
2 blocks and the absolute value is lower from 4 blocks to 1,024, by
roughly 0.3 to 0.6 in log-loss (about −4.0 against −3.5 at 1,024 blocks).
The paper calls this "dramatically" better training performance. Its
feature-diversity measurement (Figure 19, the same setup) puts the absolute
value's diversity higher than ReLU's, as the argument predicts.

## Conditions

**Training loss, on one small task.** Every number is training loss on
CIFAR-10, with the input and output layers frozen. No held-out accuracy is
reported, so whether the lower training loss is better generalisation or
better fitting is not shown.

**Block depth 1 only.** The paper's §9 puts Transformers at block depth 2
and argues that its depth parameterization does not carry over there; the
nonlinearity is not tested at block depth 2 at all. [SOTA-275](SOTA-275.md) picks the
depth rule from the number of layers on a branch for the same reason, and
the practice here sits on the one-layer side of that split.

**Under Depth-µP.** The argument is about the Depth-µP limit, where
pre-activations are close to independent Gaussians. The comparison is not
run under standard parameterization or under CompleteP's 1/L multiplier.

**Against ReLU only.** No smooth even function, and none of the gated
activations transformers use ([SOTA-034](SOTA-034.md)), is compared.

## Source

Yang, Yu, Zhu and Hayou (2023), [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md) — Tensor Programs VI, §8.3,
Figures 3 and 19.

## Known implementations

-
