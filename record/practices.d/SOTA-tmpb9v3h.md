---
status: Deferred
promote_when: >-
  A reading of WARM (LIT-tmpq44yx) that finds its comparison controlled, or
  a second group's RLHF run comparing a policy trained against a
  weight-averaged reward model with one trained against the best single
  member and against a prediction ensemble of the same members, at matched
  KL from the initial policy, scored by a judge that is not one of the
  reward models, with more than one run. What would not count: another model
  report that names WARM in its post-training recipe, as Gemma 3 does, or a
  reward-model accuracy gain on in-distribution preference data, which is
  not where reward hacking happens.
consensus: unreplicated
consensus_note: >-
  One group. WARM was published by Google DeepMind authors, and the record's
  one adopter, Gemma 3 (LIT-868), is the same lab and names only an
  "improved version" whose changes it does not give. No other group in the
  record uses it or disagrees with it.
title: 'Against reward hacking in RLHF, fine-tune several reward models from one pretrained initialization and use their weight average as the reward'
version: 1
tags:
- adaptation-and-tuning
- model-stability
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-868 (Gemma 3, §3) is adoption: its RL phase is "based on improved
# versions of BOND, WARM, and WARP", with no ablation of any of them.
- LIT-868
introduced_by:
# WARM (Ramé et al., 2024), registered from its abstract and not read.
- LIT-tmpq44yx
implementations:
- Gemma 3
summary: >-
  Ramé et al. (2024), [LIT-tmpq44yx](../literature.d/LIT-tmpq44yx.md), adopted by Gemma 3 ([LIT-868](../literature.d/LIT-868.md)). Fine-tune
  several reward models from the same pretrained weights with different
  runs, average their weights into one reward model, and optimize the policy
  against that. The abstract claims the average is more robust to the
  distribution shift of RL and to noisy preferences than any one member, at
  the inference cost of one model, and a 79.4% win rate on summarization for
  a policy trained against it. Deferred: the paper is registered from its
  abstract, and the record's other evidence is one adoption by the same lab.
---
<!-- inactive-ok-file: LIT-tmpq44yx — Deferred; cited as related work, its status noted where it bears -->

# SOTA-tmpb9v3h: Against reward hacking in RLHF, fine-tune several reward models from one pretrained initialization and use their weight average as the reward

## What to do

Filed at the record's owner's decision as a method in use, not as a finding
([DP-006](../../docs/design-principles.md#dp-6)). As its origin describes it ([LIT-tmpq44yx](../literature.d/LIT-tmpq44yx.md), from the abstract):

1. Fine-tune M reward models on the preference data, all from the same
   pretrained initialization, varying the runs (the abstract does not say
   which hyperparameters vary).
2. Average their weights into one reward model.
3. Run RL, or best-of-N selection, against the averaged model.

## Why

The problem it addresses is measured in the record: optimizing a policy
against a learned reward model raises the true reward and then lowers it as
the policy moves away from its start, under both best-of-n and PPO, and
larger reward models push the turning point further out ([LIT-795](../literature.d/LIT-795.md), synthetic
gold labels, one environment). WARM's abstract names two causes on the
reward model's side, distribution shift during RL and inconsistent
preferences, and claims that a weight average of reward models is more
reliable under the first and more robust to the second than one model, at
the cost of one forward pass rather than an ensemble's M. Its headline is a
79.4% win rate for a policy RL-tuned against WARM over one tuned against a
single reward model, on summarization ([LIT-tmpq44yx](../literature.d/LIT-tmpq44yx.md), abstract).

Gemma 3's RL fine-tuning phase is "based on improved versions of BOND, WARM,
and WARP" ([LIT-868](../literature.d/LIT-868.md), §3). That is adoption by the lab that wrote the method:
the report says neither what was improved nor what WARM did for Gemma 3, and
its post-training comparison, Gemma 3 IT against Gemma 2 IT (Table 6),
changes the pretrained model as well.

The averaging is the move of model soups ([LIT-675](../literature.d/LIT-675.md)) applied to the reward
model. [SOTA-409](SOTA-409.md) rests on it for classifiers and adds the condition that the
models share a pretrained initialization, which WARM also requires.

## Conditions

**The record has not read the evidence.** Everything about WARM's own
results here is from its abstract: the win rate's judge, the reward model
sizes, the number of members, the number of runs and the comparison with a
prediction ensemble are all unknown until it is read.

**Shared initialization is required.** The abstract relies on reward models
fine-tuned from one pretrained model staying linearly mode connected. Reward
models from different bases cannot be averaged this way.

**[SOTA-409](SOTA-409.md)'s warning may apply.** In model soups, a uniform average of every
sweep member could come out worse than the best single member, which is why
[SOTA-409](SOTA-409.md) adds members greedily by held-out score ([LIT-675](../literature.d/LIT-675.md)). Whether WARM's
uniform average needs the same guard is not known here; a held-out
preference set to check the averaged reward model against its members is
cheap.

**What would show it works is not reward-model accuracy.** The claimed gain
is robustness under the policy's shift; an in-distribution preference
accuracy number does not test it. Judge it by the policy's quality under a
judge that is not one of the reward models, at matched KL.

## Source

Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3, §3, adoption. Read in full: [NOTE-442](../notes.d/NOTE-442.md).
Ramé et al. (2024), [LIT-tmpq44yx](../literature.d/LIT-tmpq44yx.md) — WARM, the origin; registered from its
abstract.

## Known implementations

- Gemma 3 ("improved version", unspecified)
