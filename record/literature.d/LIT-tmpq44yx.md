---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as a method a filed model report names; not read
title: 'WARM: On the Benefits of Weight Averaged Reward Models'
version: 1
tags:
- adaptation-and-tuning
- model-stability
- reinforcement-learning
date: '2026-12-10'
published: '2024-01-22'
arxiv: '2401.12187'
first_author: 'Ramé'
keywords:
- 'reward hacking'
- 'reward models'
- 'weight averaging'
- 'linear mode connectivity'
- 'RLHF'
implementations:
- 'Gemma 3'
summary: >-
  Ramé et al. (2024), [ARXIV-2401.12187](https://arxiv.org/abs/2401.12187). To make the reward model in RLHF harder to hack, fine-tune several reward models from a shared pretrained initialization and average their weights. The abstract claims this is cheaper than ensembling predictions and more robust to distribution shift and to inconsistent preferences, with a 79.4% win rate for a policy trained against the averaged model over one trained against a single reward model, on summarization.
---
<!-- inactive-ok-file: SOTA-tmpb9v3h — Deferred; cited as related work, its status noted where it bears -->

# LIT-tmpq44yx: WARM: On the Benefits of Weight Averaged Reward Models

Alexandre Ramé, Nino Vieillard, Léonard Hussenot, Robert Dadashi, Geoffrey Cideron, Olivier Bachem, Johan Ferret (2024) — [ARXIV-2401.12187](https://arxiv.org/abs/2401.12187)

## Key takeaways

- Claimed: reward hacking in RLHF has two main causes on the reward-model
  side, distribution shift during RL and inconsistency in the human
  preferences it was trained on.
- Claimed: reward models fine-tuned from the same pretrained weights stay
  linearly mode connected, so they can be averaged in weight space into one
  model (WARM).
- Claimed: the average is cheaper than an ensemble of predictions and more
  reliable under shift and more robust to preference noise.
- Claimed: on summarization, with best-of-N and RL, a policy RL-tuned
  against WARM wins 79.4% of comparisons against one tuned against a single
  reward model.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

RLHF policies can exploit flaws in their reward model and collect high
reward without meeting the objective. The paper proposes training several
reward models and merging them by averaging their weights, relying on the
observation that fine-tunes of one pretrained model remain linearly mode
connected. It evaluates the merged reward model on summarization, under
best-of-N selection and under RL.

## Standing in the record

Registered because the Gemma 3 report ([LIT-868](LIT-868.md)) says its RL fine-tuning
phase is "based on improved versions of BOND, WARM, and WARP", naming this
paper. It is the same weight-averaging move as
model soups ([LIT-675](LIT-675.md)), applied to the reward model. `Deferred` because
nobody has read it here, not on merit, and Gemma 3's use is adoption, not
evidence that it works ([DP-005](../../docs/design-principles.md#dp-5)).

It is the origin named by [SOTA-tmpb9v3h](../practices.d/SOTA-tmpb9v3h.md), which files the weight-averaged reward model `Deferred` from Gemma 3's adoption; this paper's 79.4% win rate, read for its judge, sizes and runs, is what that practice would need to move.
