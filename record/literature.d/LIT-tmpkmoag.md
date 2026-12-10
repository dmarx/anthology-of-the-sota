---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as one of two parts a filed practice combines; not read
title: 'Recursive Self-Aggregation Unlocks Deep Thinking in Large Language Models'
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
- reinforcement-learning
date: '2026-12-10'
published: '2025-09-30'
arxiv: '2509.26626'
first_author: 'Venkatraman'
keywords:
- 'test-time scaling'
- 'self-aggregation'
- 'self-refinement'
- 'evolutionary methods'
- 'aggregation-aware reinforcement learning'
implementations: []
summary: >-
  Venkatraman et al. (2025), [ARXIV-2509.26626](https://arxiv.org/abs/2509.26626). Recursive Self-Aggregation (RSA) scales test-time compute by keeping a population of reasoning chains and, each round, having the model aggregate random subsets of them into new candidates, combining parallel sampling with sequential refinement. The abstract claims gains that grow with budget across tasks and model families, Qwen3-4B-Instruct competitive with DeepSeek-R1 and o3-mini (high), and further gains from RL that trains the model to aggregate.
---
<!-- inactive-ok-file: SOTA-tmp1cffj — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpkmoag: Recursive Self-Aggregation Unlocks Deep Thinking in Large Language Models

Siddarth Venkatraman, Vineet Jain, Sarthak Mittal, Vedant Shah, Johan Obando-Ceron, Yoshua Bengio, Brian R. Bartoldson, Bhavya Kailkhura, Guillaume Lajoie, Glen Berseth, Nikolay Malkin, Moksh Jain (2025) — [ARXIV-2509.26626](https://arxiv.org/abs/2509.26626)

## Key takeaways

- Claimed: test-time compute can be scaled in parallel (choosing among
  independent solutions) or sequentially (self-refinement), and RSA, an
  evolutionary-style method, gets the benefits of both.
- Claimed: each RSA step refines a population of candidate chains by
  aggregating subsets of them, and the improved population is the pool for
  the next step.
- Claimed: RSA's gains grow with compute across diverse tasks, model
  families and sizes; with Gemini 3 Flash it is near the top of the
  ARC-AGI-2 public leaderboard, and it lets Qwen3-4B-Instruct-2507 compete
  with DeepSeek-R1 and o3-mini (high), beating purely parallel and purely
  sequential scaling on AIME-25, HMMT-25, Reasoning Gym, LiveCodeBench-v6
  and SuperGPQA.
- Claimed: an aggregation-aware RL approach, training the model to combine
  solutions, adds significant further gains.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

The paper proposes a test-time scaling method in which the model is shown
several of its own candidate solutions and asked to produce a better one,
recursively over rounds, and a matching training method that teaches the
model to do this aggregation well.

## Standing in the record

Registered because [SOTA-tmp1cffj](../practices.d/SOTA-tmp1cffj.md), which recommends Markovian RSA, names
RSA as one of the two methods it combines; the body of that practice cites
this paper as the source of the population-and-aggregation loop and of the
idea of training for aggregation. Its `introduced_by` stays [LIT-867](LIT-867.md), whose
combination it is. `Deferred` because nobody has read it here, not on merit.
