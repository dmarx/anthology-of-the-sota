---
number: 129
status: Active
title: 'Build a reasoning model in three stages: pretrain on general data, SFT on reasoning traces, then RL with verifiable rewards'
version: 2
history:
- version: 2
  date: '2026-09-07'
  note: >-
    Re-sourced. The practice named only Olmo 3, which had the effect of
    attributing a two-lab result to the lab that wrote it down last: LIT-172
    is where RLVR was named and published in full, and it is this practice's
    third stage. LIT-128 is an independent instance of the whole recipe on a
    different base. LIT-127, LIT-129 and LIT-119 stay in the body — the RL
    algorithm, half the recipe at 135M, and an arithmetic aside in the
    conditions are not what the recommendation rests on. The recommendation
    is unchanged.
tags:
- adaptation-and-tuning
- reinforcement-learning
date: '2026-09-05'
source:
# Olmo 3 is the open statement of the recipe, LIT-172 is where the RLVR stage
# was named and demonstrated, and LIT-128 is an independent instance of the
# whole recipe on a different base. LIT-127 (the RL algorithm), LIT-129 (half
# the recipe at 135M) and LIT-119 (an arithmetic aside in the conditions) are
# cited in the body and are not what the recommendation rests on.
- LIT-130
- LIT-172
- LIT-128
introduced_by:
- LIT-130
# pattern-ok: retired-citations SOTA-130 — a Proposed variation, named in the summary on purpose
summary: >-
  Olmo Team (2025), [LIT-130](../literature.d/LIT-130.md) — the recipe behind every open reasoning model
  at 7B and above, released in Olmo 3 with every stage and checkpoint in
  the open. Filed so its variations ([SOTA-130](SOTA-130.md)) and its tiny-scale successor
  ([SOTA-123](SOTA-123.md)) have something to be traced back to.
compared_against:
- SOTA-130
---
<!-- pattern-ok-file: retired-citations LIT-906, SOTA-547 — Deferred; cited as related work, its status noted where it bears -->

# SOTA-129: Build a reasoning model in three stages: pretrain on general data, SFT on reasoning traces, then RL with verifiable rewards

## Source

Olmo Team (2025), [LIT-130](../literature.d/LIT-130.md) — the Olmo 3 model flow. Lambert et al. (2024),
[LIT-172](../literature.d/LIT-172.md) — Tulu 3, where the final stage was named. Falcon-LLM Team (2025),
[LIT-128](../literature.d/LIT-128.md) — the same recipe on a different base.

The standard reasoning curriculum, stated as Olmo 3 runs it in the open: a
base model pretrained on a general mixture; supervised fine-tuning on
reasoning traces so the model produces long chains of thought in the
expected format; a preference-tuning stage; then reinforcement learning with
verifiable rewards — rule-based checkers for math, test cases for code — to
push accuracy past what imitation reaches. GRPO ([LIT-127](../literature.d/LIT-127.md)) is the usual RL
algorithm. Falcon-H1R ([LIT-128](../literature.d/LIT-128.md)) is the same recipe on a hybrid 7B base, and
the 135M write-up in [LIT-129](../literature.d/LIT-129.md) is a small instance of the SFT-then-preference
half.

**Where the last stage comes from.** Olmo 3 is the open, end-to-end statement
of the curriculum, but it is not where reinforcement learning from verifiable
rewards was introduced. Tulu 3 ([LIT-172](../literature.d/LIT-172.md)) named RLVR as a stage and published
the recipe in full — data, code, decontamination and the negative results —
and this practice's third step is that stage. The note was sourced only to
Olmo 3 until [#58](https://github.com/dmarx/anthology-of-the-sota/issues/58), which had the effect of attributing a two-lab result to the
lab that wrote it down last.

Conditions: this is the recipe at 7B and above, where the reasoning corpus
is small next to the model's memorization window and a from-scratch mix
could not carry it ([LIT-119](../literature.d/LIT-119.md)'s own arithmetic gives a 100B model a window
near 5000 GT against a 5 GT SFT set). Each stage costs a separate run and a
separate set of hyperparameters, and the RL stage is the sensitive one.

## Successors and variations

<!-- pattern-ok: retired-citations SOTA-130 — a Proposed variation, named as such -->
- **Drop the SFT stage** ([SOTA-130](SOTA-130.md)): RL with verifiable rewards directly on
  the base model, Olmo 3's RL-Zero track. Filed as *Proposed* because its
  source frames it as an experimental pathway.
- **Collapse pretraining and SFT** ([SOTA-123](SOTA-123.md)): for tiny models, pretrain
  from scratch on the reasoning or SFT mixture and keep only the RL stage.
  [LIT-119](../literature.d/LIT-119.md) shows it beating this recipe at 90M and 0.6B; the same source
  says it should not hold at 100B.
- **Reasoning data in every phase** ([SOTA-547](SOTA-547.md)): long chain-of-thought
  traces mixed into pretraining and made most of midtraining, as ZAYA1-8B
  ([LIT-867](../literature.d/LIT-867.md)) does after Front-Loading Reasoning ([LIT-906](../literature.d/LIT-906.md)), filed
  `Deferred` because nothing compares it with this recipe.
- **Collapse all three**: [LIT-119](../literature.d/LIT-119.md) lists merging the RL phase into
  pretraining as future work. Nothing in the record does it yet.
