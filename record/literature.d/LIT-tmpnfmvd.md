---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with §5 and Appendix A.2 checked for the logit clipping; not read through, and the skim is on record as NOTE-tmp1v7jo
title: 'Neural Combinatorial Optimization with Reinforcement Learning'
version: 1
tags:
- combinatorial-optimization
- graphs-and-networks
- training-optimization
- attention-techniques
- model-architecture
- reinforcement-learning
date: '2026-12-10'
published: '2016-11-29'
arxiv: '1611.09940'
first_author: 'Bello'
keywords:
- 'combinatorial optimization'
- 'traveling salesman problem'
- 'pointer network'
- 'policy gradient'
- 'reinforcement learning'
implementations: []
summary: >-
  Bello et al. (2016), [ARXIV-1611.09940](https://arxiv.org/abs/1611.09940). A recurrent pointer network, given city coordinates, outputs a distribution over tours and is trained by policy gradient with negative tour length as the reward, either across training graphs or on each test graph alone. The abstract claims close to optimal tours on 2D Euclidean graphs of up to 100 nodes and optimal KnapSack solutions up to 200 items. Its appendix bounds the pointer's logits with C·tanh to aid exploration.
---
<!-- inactive-ok-file: NOTE-tmp1v7jo, SOTA-tmpjplen — Deferred/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmpnfmvd: Neural Combinatorial Optimization with Reinforcement Learning

Irwan Bello, Hieu Pham, Quoc V. Le, Mohammad Norouzi, Samy Bengio (2016) — [ARXIV-1611.09940](https://arxiv.org/abs/1611.09940)

## Key takeaways

- Claimed: neural networks trained with reinforcement learning can tackle
  combinatorial optimization; for the TSP, a recurrent network predicts a
  distribution over city permutations and is trained by policy gradient
  with negative tour length as the reward.
- Claimed: learning on a set of training graphs and learning on each test
  graph individually are both viable, the latter at greater expense.
- Claimed: without much engineering or heuristic design, the method gets
  close to optimal results on 2D Euclidean graphs of up to 100 nodes.
- Claimed: on KnapSack the same method finds optimal solutions for
  instances of up to 200 items.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

The policy is a pointer network: an encoder reads the cities and a decoder
points at the next city with an attention function whose logits define the
output distribution. Appendix A.2 gives two changes to that distribution to
help exploration: a softmax temperature, and logit clipping, which replaces
the logits u with C · tanh(u) so they stay within ±C. The RL experiments
clip to [−10, 10] and report that it "helps with exploration and yields
marginal performance gains" (§5).

## Standing in the record

Registered because [SOTA-tmpjplen](../practices.d/SOTA-tmpjplen.md) (bound the attention logits and the final
output logits with a tanh soft-cap) records that Gemma 2 ([LIT-883](LIT-883.md)) cites
this paper for the cap. It is the older, narrower form: one tanh cap on a
pointer network's output logits, for exploration under RL, where the
practice caps every attention layer's logits and the language model's
output logits, so the practice's origin stays [LIT-883](LIT-883.md). `Deferred` because
nobody has read it here, not on merit.

The sections read while registering it are recorded as [NOTE-tmp1v7jo](../notes.d/NOTE-tmp1v7jo.md), `Skimmed`;
that is a skim and not a reading a practice can be sourced from.
