---
status: Deferred
promote_when: >-
  A reading of WARP (LIT-tmpa8elf) that finds each of its three merges
  compared against the same RLHF run without it, or a second group's RLHF
  comparison of the merged policy against the best single run at matched KL
  from the initialization, with its reward and its retained pretrained
  ability both reported and more than one run per arm. What would not count:
  another model report that averages its post-training runs, as Gemma 2 and
  Gemma 3 do, or a gain in reward alone, since a merge toward the
  initialization is meant to trade reward for what the KL protects.
consensus: unreplicated
consensus_note: >-
  One group. WARP is from Google DeepMind authors, and both adopters in the
  record, Gemma 2 (LIT-883) and Gemma 3 (LIT-868), are the same lab; neither
  ablates it. No other group in the record uses or disputes it.
title: 'In RLHF, merge policies in weight space: anchor the KL to a moving average of the policy, merge independently trained policies, and interpolate the merge back toward the initialization'
version: 1
tags:
- adaptation-and-tuning
- training-optimization
- model-stability
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-868 (Gemma 3, §3) is adoption: its RL phase is "based on improved
# versions of BOND, WARM, and WARP". LIT-883 (Gemma 2, §4) is adoption of
# the merging step: it averages models from post-training runs with
# different hyperparameters, citing WARP. Neither ablates it.
- LIT-868
- LIT-883
introduced_by:
# WARP (Ramé et al., 2024), registered from its abstract and not read.
- LIT-tmpa8elf
implementations:
- Gemma 2
- Gemma 3
summary: >-
  Ramé et al. (2024), [LIT-tmpa8elf](../literature.d/LIT-tmpa8elf.md), adopted by Gemma 2 ([LIT-883](../literature.d/LIT-883.md)) and Gemma 3
  ([LIT-868](../literature.d/LIT-868.md)). Merge in weight space at three points of an RLHF round: use an
  exponential moving average of the policy as the KL anchor, merge several
  independently RL-tuned policies by spherical interpolation, and
  interpolate the merge linearly back toward the initialization; then repeat
  from the result. The abstract claims a better KL-reward trade-off. Deferred:
  the paper is registered from its abstract, and both adoptions are by the
  same lab with no ablation.
---
<!-- inactive-ok-file: LIT-tmpa8elf — Deferred; cited as related work, its status noted where it bears -->

# SOTA-tmpet3ju: In RLHF, merge policies in weight space: anchor the KL to a moving average of the policy, merge independently trained policies, and interpolate the merge back toward the initialization

## What to do

Filed at the record's owner's decision as a method in use, not as a finding
([DP-006](../../docs/design-principles.md#dp-6)). As its origin describes it ([LIT-tmpa8elf](../literature.d/LIT-tmpa8elf.md), from the abstract), one
round of WARP is:

1. Run several RLHF fine-tunings of the policy from the same
   initialization, each regularized by a KL term toward an exponential
   moving average of the policy itself rather than toward the fixed
   supervised model.
2. Merge the resulting policies by spherical interpolation.
3. Interpolate the merged policy linearly back toward the initialization.

Then start the next round from the result.

## Why

The KL penalty in RLHF keeps the policy near its supervised start, which
protects what pretraining taught it and also caps the reward it can reach.
WARP's abstract claims that merging in weight space eases that trade-off:
the moving anchor relaxes the constraint gradually, the merge of independent
runs combines their gains, and the interpolation toward the start recovers
pretrained ability, so that iterated rounds reach more reward at a given KL
([LIT-tmpa8elf](../literature.d/LIT-tmpa8elf.md), abstract; its evidence is Gemma policies, not read here).

The record holds the measured trade-off WARP addresses: against a learned
reward, true reward rises and then falls with distance from the initial
policy, and in that study a KL penalty in the reward did not improve true
reward at a given KL and acted like early stopping ([LIT-795](../literature.d/LIT-795.md), one
environment, synthetic labels).

Gemma 2 averages "different models obtained by running our pipeline with
different hyperparameters", citing WARP, and nothing in the report measures
what the averaging did ([LIT-883](../literature.d/LIT-883.md), §4; [NOTE-448](../notes.d/NOTE-448.md)). Gemma 3's RL phase is "based
on improved versions of BOND, WARM, and WARP", with the improvements unstated
and no ablation ([LIT-868](../literature.d/LIT-868.md), §3). Both are adoption by the lab that wrote the
method.

Two of WARP's three steps are moves the record holds for supervised
fine-tuning. The merge of independent runs is model soups ([LIT-675](../literature.d/LIT-675.md)), which
[SOTA-409](SOTA-409.md) recommends for fine-tuning sweeps. The interpolation back toward the
initialization is WiSE-FT ([LIT-674](../literature.d/LIT-674.md)), which [SOTA-407](SOTA-407.md) recommends at about half
way for a fine-tuned zero-shot model, trading little in-distribution accuracy
for robustness under shift. WARP carries both to RLHF policies.

## Conditions

**The record has not read the evidence.** Which of the three merges matters,
how many runs are merged, the interpolation weights, and the number of runs
behind each comparison are unknown here until WARP is read.

**Each RL run is a full run.** Merging M independent policies costs M RLHF
runs per round, and WARP iterates rounds. Gemma 2's merge of hyperparameter
variants is the cheap form: runs a sweep would have produced anyway, which
is [SOTA-409](SOTA-409.md)'s argument.

**All merged policies must share an initialization.** Interpolation in
weight space relies on linear mode connectivity among fine-tunes of one
model, as [SOTA-407](SOTA-407.md) and [SOTA-409](SOTA-409.md) both require.

**Judge it on both axes.** A merge toward the initialization lowers reward
by design; the claim is a better trade-off, so report reward and retained
general ability at matched KL, not reward alone.

## Source

Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3, §3, adoption. Read in full: [NOTE-442](../notes.d/NOTE-442.md).
Gemma Team (2024), [LIT-883](../literature.d/LIT-883.md) — Gemma 2, §4, adoption of the merge. Read in
full: [NOTE-448](../notes.d/NOTE-448.md).
Ramé et al. (2024), [LIT-tmpa8elf](../literature.d/LIT-tmpa8elf.md) — WARP, the origin; registered from its
abstract.

## Known implementations

- Gemma 2 (averaging of post-training runs with different hyperparameters)
- Gemma 3 ("improved version", unspecified)
