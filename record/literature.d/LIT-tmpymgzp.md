---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as the origin a filed practice names; not read
title: 'Stabilizing MoE Reinforcement Learning by Aligning Training and Inference Routers'
version: 1
tags:
- adaptation-and-tuning
- model-stability
- model-architecture
- systems-optimization
- reinforcement-learning
date: '2026-12-10'
published: '2025-10-13'
arxiv: '2510.11370'
first_author: 'Ma'
keywords:
- 'mixture-of-experts'
- 'reinforcement learning'
- 'training-inference mismatch'
- 'Rollout Routing Replay'
- 'R3'
implementations: []
summary: >-
  Ma et al. (2025), [ARXIV-2510.11370](https://arxiv.org/abs/2510.11370). In RL on mixture-of-experts language models, the inference engine and the trainer route tokens to different experts, and even repeated forward passes in one framework can disagree, which the authors tie to training collapse. Rollout Routing Replay (R3) records the engine's routing and replays it in the trainer; the abstract claims it lowers the training-inference KL, prevents collapse and beats GSPO and TIS.
---
<!-- inactive-ok-file: SOTA-tmps4ydg — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpymgzp: Stabilizing MoE Reinforcement Learning by Aligning Training and Inference Routers

Wenhan Ma, Hailin Zhang, Liang Zhao, Yifan Song, Yudong Wang, Zhifang Sui, Fuli Luo (2025), *ICML 2026* — [ARXIV-2510.11370](https://arxiv.org/abs/2510.11370)

## Key takeaways

- Claimed: in MoE models, routing makes RL unstable, up to catastrophic
  collapse, and the routing chosen in training and in inference differs
  noticeably.
- Claimed: even under identical conditions, the routing framework can pick
  different experts on repeated forward passes.
- Claimed: Rollout Routing Replay (R3), which records the routing
  distributions of the inference engine and replays them during training,
  significantly reduces the training-inference policy KL and the extreme
  discrepancies, without slowing training.
- Claimed: across various settings R3 stabilizes RL, prevents collapse, and
  outperforms GSPO and TIS.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

RL is now a main route to stronger language models, but in a
mixture-of-experts model the router is a source of instability. The paper
measures the consistency of routing between the inference engine that
samples rollouts and the stack that trains on them, finds it poor, and
proposes fixing the trainer to the engine's recorded routing. It reports
experiments comparing the fix with two other remedies for off-policy
mismatch.

## Standing in the record

Registered as the origin of router replay: [SOTA-tmps4ydg](../practices.d/SOTA-tmps4ydg.md), which recommends
replaying the inference engine's expert choices in the trainer, names this
paper as where the method was first stated, and holds it as its
`introduced_by`. Its evidence rests on ZAYA1-8B ([LIT-867](LIT-867.md)), which adopts the
method from this paper. `Deferred` because nobody has read it here, not on
merit; its experiments may bear on that practice's status, which the
abstract alone cannot.
