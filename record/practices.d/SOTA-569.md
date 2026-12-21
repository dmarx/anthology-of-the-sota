---
number: 569
status: Proposed
formerly:
- SOTA-tmpklbq2
promote_when: >-
  A run of the same asynchronous RL job under two or three dispatch
  granularities, everything else matched, reporting rollout concurrency
  over time, throughput, and the training metrics whose oscillation is
  the claimed failure, as curves or numbers, with the length bias and
  off-policy controls held fixed. What would not satisfy it: another
  framework adopting sample-level dispatch, or a throughput figure for
  asynchronous against synchronous rollouts, which is a different claim.
consensus: unreplicated
consensus_note: >-
  One lab's account of its own infrastructure, DeepSeek-V4.1-Flash
  (LIT-877, §5.2.1): two alternatives tried and abandoned, each failure
  described in a sentence. Asynchronous rollouts themselves are credited to
  GLM-5 and Kimi K2.5, neither in the record; whether those
  dispatch at the same granularity is not said.
title: "In asynchronous RL with group baselines, dispatch the next prompt whenever a group's worth of samples has completed, from any groups, not per batch or per finished group"
version: 1
tags:
- adaptation-and-tuning
- systems-optimization
- distributed-optimization
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-877 (§5.2.1) describes the three granularities it tried and why it
# abandoned two. The failures are reported qualitatively, with no curve.
- LIT-877
introduced_by:
- LIT-877
extends:
- SOTA-145
implementations:
- DeepSeek-V4.1-Flash post-training (RL and on-policy distillation)
summary: >-
  DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §5.2.1. When rollouts run asynchronously
  under a cap on in-flight samples, count completed samples rather than
  completed batches or groups: each time a GRPO group's worth has finished,
  from whichever groups, dispatch the next prompt. Topping up a batch at a
  time made training metrics oscillate; waiting for a whole group stalled
  on long-tail samples. Both reported in words.
---
<!-- pattern-ok-file: retired-citations SOTA-540 — Deferred; cited as related work, its status noted where it bears -->

# SOTA-569: In asynchronous RL with group baselines, dispatch the next prompt whenever a group's worth of samples has completed, from any groups, not per batch or per finished group

## What to do

In RL post-training where rollout generation runs asynchronously from the
trainer and the job holds a target number of in-flight samples:

1. Count newly **completed samples**, across all groups.
2. Each time the count reaches the group size of the next prompt, dispatch
   that prompt (its whole group), and reset the count.
3. Do not top up a full batch after each training iteration, and do not
   wait for one prompt's group to finish before dispatching the next
   prompt.

This rule exists because of [SOTA-145](SOTA-145.md)'s group baseline. A GRPO-style
advantage is computed within a group of samples for one prompt, so a
prompt must be dispatched as a whole group; this practice says how to
pace those groups so the in-flight count stays level.

## Why

**Keep concurrency steady.** [LIT-877](../literature.d/LIT-877.md) reports trying three granularities
for DeepSeek-V4.1-Flash's post-training, with rollout and training
co-located and time-shared on the same devices:

- **Batch level.** Dispatch several extra batches at the start, then a
  full batch after each training iteration. This "caused severe
  oscillations in training metrics, indicating that batch-level
  granularity was too coarse".
- **Prompt level.** Dispatch a new prompt when one group finishes. This
  "stalled easily on long-tail samples within a GRPO group, making it
  difficult to smoothly maintain the target rollout concurrency".
- **Sample level**, the final choice. It "helps maintain a steady rollout
  concurrency throughout training".

Both failures are mechanical. Refilling a batch at a time makes the number
of in-flight samples swing between a full extra batch and nearly none.
Waiting for a whole group ties dispatch to the slowest sample in it, and
with long reasoning or agent rollouts the slowest sample is far slower
than the median.

## Conditions

- **Qualitative.** No curve, throughput figure or metric trace is shown
  for any of the three. The account is of one team's tuning of its own
  system
- **The other half of the recipe is needed.** Asynchronous rollouts bring
  two side effects [LIT-877](../literature.d/LIT-877.md) handles separately (§5.2.2): early batches are
  skewed toward short samples, which it controls by per-dataset concurrency
  limits and by discarding early short returns, and samples are partly
  off-policy, which it bounds through the dispatch and waiting logic and a
  loss mask on stale tokens. Sample-level dispatch keeps more samples in
  flight and so is not separable from those controls. How to correct a
  stale policy's samples is a separate question ([SOTA-540](SOTA-540.md) takes up
  one part of it)
- **Group baselines assumed.** The trigger is a group's worth of samples.
  A critic-based method with no groups has no prompt-level stall to avoid
- **Co-located rollout and training.** Training preempts rollouts once
  enough samples have accumulated. Whether the same choice holds with
  separate rollout and training clusters is not addressed

## Source

DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §5.2.

## Known implementations

- DeepSeek-V4.1-Flash
