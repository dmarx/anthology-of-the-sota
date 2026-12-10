---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as one of two parts a filed practice combines; not read
title: 'The Markovian Thinker: Architecture-Agnostic Linear Scaling of Reasoning'
version: 1
tags:
- adaptation-and-tuning
- inference-optimization
- agents-and-environments
- reinforcement-learning
date: '2026-12-10'
published: '2025-10-08'
arxiv: '2510.06557'
first_author: 'Aghajohari'
keywords:
- 'Markovian Thinking'
- 'Delethink'
- 'reasoning'
- 'reinforcement learning'
- 'linear compute'
- 'long chain of thought'
implementations: []
summary: >-
  Aghajohari et al. (2025), [ARXIV-2510.06557](https://arxiv.org/abs/2510.06557). Markovian Thinking has a reasoning policy condition on a constant-size state rather than on its whole chain of thought; Delethink, the RL environment that instantiates it, resets the context at the end of each fixed-size chunk and keeps only a short carry-over. The abstract claims an R1-Distill 1.5B model reasoning in 8K chunks matches or beats LongCoT-RL with a 24K budget, keeps improving at test time where LongCoT plateaus, and costs about a quarter of the compute at 96K thinking length.
---
<!-- inactive-ok-file: SOTA-tmp1cffj — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpgf5j9: The Markovian Thinker: Architecture-Agnostic Linear Scaling of Reasoning

Milad Aghajohari, Kamran Chitsaz, Amirhossein Kazemnejad, Sarath Chandar, Alessandro Sordoni, Aaron Courville, Siva Reddy (2025) — [ARXIV-2510.06557](https://arxiv.org/abs/2510.06557)

## Key takeaways

- Claimed: in the standard RL thinking environment the state is the prompt
  plus all prior reasoning tokens, so it is unbounded and attention pays
  quadratic compute as thoughts lengthen.
- Claimed: conditioning the policy on a constant-size state decouples
  thinking length from context size, giving linear compute and constant
  memory.
- Claimed: in Delethink, reasoning proceeds in fixed-size chunks; at each
  boundary the environment resets the context and re-seeds the prompt with
  a short carry-over, and RL teaches the policy to write, near the end of
  each chunk, a textual state sufficient to continue.
- Claimed: an R1-Distill 1.5B model reasoning in 8K-token chunks thinks up
  to 24K tokens and matches or surpasses LongCoT-RL trained with a 24K
  budget, and continues to improve under test-time scaling where LongCoT
  plateaus.
- Claimed: at 96K average thinking length, LongCoT-RL is estimated at 27
  H100-months against 7 for Delethink.
- Claimed: off-the-shelf reasoning models from 1.5B to 120B often produce
  Markovian traces zero-shot, which gives RL positive samples to start
  from.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

The paper argues that the cost of long reasoning comes from the shape of
the RL environment rather than from the model, and redesigns the
environment so that the model reasons in bounded chunks and carries
forward only a short state of its own writing.

## Standing in the record

Registered because [SOTA-tmp1cffj](../practices.d/SOTA-tmp1cffj.md), which recommends Markovian RSA, names
the Markovian Thinker as one of the two methods it combines; the body of
that practice cites this paper as the source of the bounded carry-over,
which there becomes the fixed-length tail of each candidate. Its
`introduced_by` stays [LIT-867](LIT-867.md), whose combination it is. `Deferred` because
nobody has read it here, not on merit.
