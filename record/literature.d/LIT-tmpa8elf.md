---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as a method a filed model report names; not read
title: 'WARP: On the Benefits of Weight Averaged Rewarded Policies'
version: 1
tags:
- adaptation-and-tuning
- training-optimization
- reinforcement-learning
date: '2026-12-10'
published: '2024-06-24'
arxiv: '2406.16768'
first_author: 'Ramé'
keywords:
- 'RLHF'
- 'KL regularization'
- 'model merging'
- 'exponential moving average'
- 'spherical interpolation'
implementations:
- 'Gemma 3'
summary: >-
  Ramé et al. (2024), [ARXIV-2406.16768](https://arxiv.org/abs/2406.16768). An RLHF procedure that merges policies in weight space at three points: an exponential moving average of the policy serves as the KL anchor, independently fine-tuned policies are merged by spherical interpolation, and the merge is linearly interpolated back toward the initialization. Iterating it is claimed to push out the KL-reward Pareto front, with Gemma policies as the evidence.
---
<!-- inactive-ok-file: LIT-tmpq44yx, SOTA-tmpet3ju — Deferred; cited as related work, its status noted where it bears -->

# LIT-tmpa8elf: WARP: On the Benefits of Weight Averaged Rewarded Policies

Alexandre Ramé, Johan Ferret, Nino Vieillard, Robert Dadashi, Léonard Hussenot, Pierre-Louis Cedoz, Pier Giuseppe Sessa, Sertan Girgin, Arthur Douillard, Olivier Bachem (2024) — [ARXIV-2406.16768](https://arxiv.org/abs/2406.16768)

## Key takeaways

- Claimed: the KL penalty that keeps an RLHF policy near its SFT
  initialization protects pretrained knowledge but limits reward, and
  weight-space merging can ease that trade-off.
- Claimed: using an exponential moving average of the policy as a moving
  KL anchor, merging independently fine-tuned policies by spherical
  interpolation, and then interpolating linearly toward the initialization
  recovers features from pretraining.
- Claimed: repeating the procedure, each round starting from the last
  round's result, gives higher reward at fixed KL.
- Claimed: Gemma policies aligned this way improve in quality and alignment
  and outperform other open-source LLMs.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

RLHF usually regularizes the policy toward its supervised starting point
with a KL term, which prevents forgetting and also caps how far reward can
be optimized. WARP addresses the trade-off by merging policies in weight
space at three stages of each round and iterating rounds, and it reports
experiments on Gemma policies.

## Standing in the record

Registered because the Gemma 3 report ([LIT-868](LIT-868.md)) says its RL fine-tuning
phase is "based on improved versions of BOND, WARM, and WARP", naming this
paper. It applies to the policy the averaging
that WARM ([LIT-tmpq44yx](LIT-tmpq44yx.md)) applies to the reward model. `Deferred` because
nobody has read it here, not on merit, and Gemma 3's use is adoption, not
evidence ([DP-005](../../docs/design-principles.md#dp-5)).

It is the origin named by [SOTA-tmpet3ju](../practices.d/SOTA-tmpet3ju.md), which files its three weight-space merges `Deferred` from the adoptions in Gemma 2 ([LIT-883](LIT-883.md)) and Gemma 3; a reading should say which of the three merges its comparisons isolate.
