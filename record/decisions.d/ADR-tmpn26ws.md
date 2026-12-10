---
status: Active
title: 'reinforcement-learning, recommender-systems, combinatorial-optimization'
version: 1
tags:
- taxonomy
- record
date: '2026-12-10'
summary: >-
  Three topics, primary-eligible, at the owner's word. Reinforcement
  learning had been carried by `adaptation-and-tuning` alone; DLRM and
  Bello et al. were registered as origins with no word for their subjects.
  About eighty documents take `reinforcement-learning`, eight take
  `recommender-systems` and two take `combinatorial-optimization`.
  Rejected: widening `adaptation-and-tuning`, and leaving the two origins
  under the nearest wrong word.
---
<!-- inactive-ok-file: LIT-tmpbv7lk, LIT-tmpnfmvd, SOTA-290, SOTA-tmprgiod, THEORY-047 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# ADR-tmpn26ws: reinforcement-learning, recommender-systems, combinatorial-optimization

## Context

Registering the origin papers for the practice sweep (curation of
2026-12-10) put two papers in the record whose subjects had no topic.
DLRM ([LIT-tmpbv7lk](../literature.d/LIT-tmpbv7lk.md)) is a recommendation model, and it was tagged
`model-architecture`, `distributed-optimization`, `representation-and-encoding`
and `systems-optimization`, each justifiable and none its subject. Bello
et al. ([LIT-tmpnfmvd](../literature.d/LIT-tmpnfmvd.md)) train a pointer network with reinforcement learning to
solve routing problems, and they were tagged `graphs-and-networks` first. The
registering worker said both tags were the nearest word rather than the right
one, which [ADR-059](ADR-059.md) calls a finding about the axis.

The third gap was older and larger. `adaptation-and-tuning`'s blurb names
"preference training and safety alignment", and every RLHF, GRPO, DPO and
evolution-strategies document had been filed under it. That holds for
the reasoning-model recipes, which are about taking a trained model
somewhere new. It does not hold for PPO ([LIT-241](../literature.d/LIT-241.md)), for Christiano et al.
([LIT-434](../literature.d/LIT-434.md)), or for the practices about rollout engines, reward hacking and
group baselines, which are about learning from a reward wherever it is
applied. Someone looking for reinforcement learning had no topic to
browse.

## Decision

Add three topics to `topics`, each primary-eligible:

- **`reinforcement-learning`**: learning from a reward rather than a target.
  It covers policy-gradient and value methods, baselines, reward models and
  their over-optimization, RL from human or verifiable feedback, rollout
  infrastructure, and the preference-optimization and evolution-strategies
  methods offered in its place. The last two belong because each is
  defined against RL, and a reader comparing them with GRPO is browsing RL.
  It is the primary topic of PPO, of Salimans et al. ([LIT-242](../literature.d/LIT-242.md)) and of [LIT-434](../literature.d/LIT-434.md).
  On the other seventy-odd documents it is a secondary topic beside
  `adaptation-and-tuning` or `generative-modeling`, which stay primary
  because those documents are mostly about adapting a model.
- **`recommender-systems`**: models that choose what a person is shown. It is
  DLRM's primary topic. It is also worn by the platform audits and the
  feed theories ([LIT-480](../literature.d/LIT-480.md), [LIT-482](../literature.d/LIT-482.md), [SOTA-290](../practices.d/SOTA-290.md), [SOTA-291](../practices.d/SOTA-291.md), [THEORY-047](../theory.d/THEORY-047.md),
  [THEORY-048](../theory.d/THEORY-048.md)), which are about what a deployed recommender does, and by
  [SOTA-tmprgiod](../practices.d/SOTA-tmprgiod.md). That practice shards an embedding table by rows, which is
  the recommender's problem, and it cites DLRM as the older form.
- **`combinatorial-optimization`**: learned solvers for discrete search. It is
  Bello et al.'s primary topic and is also worn by [LIT-817](../literature.d/LIT-817.md), whose benchmark
  includes travelling-salesman edge classification.

Primary topics moved on four documents only: the three above for
`reinforcement-learning`, and DLRM and Bello for the other two. Every
other addition is a secondary tag, so no index reorders.

## Alternatives considered

- **Widen `adaptation-and-tuning`'s blurb.** It already names preference
  training. But PPO, Christiano et al., Flow-GRPO's sampler theory
  ([THEORY-122](../theory.d/THEORY-122.md)) and the rollout-engine practices are not about adapting a
  model. They would stay under the nearest wrong word, which [ADR-059](ADR-059.md) forbids.
- **One topic, `decision-making`, for RL, recommenders and routing.** All
  three choose actions, but a reader browsing for GRPO is not looking for
  embedding-table sharding. One word that has to be explained three ways is
  three words.
- **Status quo.** It leaves the two origins mis-filed and RL with no
  topic. The cost is the one [ADR-064](ADR-064.md) recorded: readers file under the
  nearest word and say so in prose nobody indexes.

## Consequences

The vocabulary has thirty-two topics, and `luria.yaml`'s comments and
CLAUDE.md say so. `combinatorial-optimization` has two documents. That is
expected of a word added because the record found a subject, and a later
reading pass on neural solvers would fill it.

Tagging was by title, summary and status note, read against each topic's
blurb, then by a body search for recommender and solver vocabulary.
About 150 documents mention RL vocabulary. Those that only mention it in passing
(a diffusion noise schedule's variance, a drafter reused for rollouts, a
large technical report with an RL stage among twenty others) were left
alone. The topic's index page lists the documents that carry it.
