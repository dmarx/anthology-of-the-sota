---
status: Deferred
status_note: seeded from the abstract on 2026-11-28; not read. Filed as a gap found while
  surveying the record for ways to steer text generation with a learned critic
title: 'SimPO: Simple Preference Optimization with a Reference-Free Reward'
version: 1
tags:
- adaptation-and-tuning
date: '2026-11-28'
published: '2024-05-23'
arxiv: '2405.14734'
doi: 10.48550/arXiv.2405.14734
first_author: Meng
keywords:
- preference-optimization
- reference-free
- length-normalized-reward
implementations: []
summary: Meng et al. (2024), [ARXIV-2405.14734](https://arxiv.org/abs/2405.14734). A DPO variant whose implicit reward is the
  sequence's *average* log-probability, which removes the reference model, plus a target margin
  in the Bradley–Terry objective. Across base and instruction-tuned Mistral, Llama 3 and Gemma
  2 setups it beats DPO and its variants (by up to 6.4 points on AlpacaEval 2 and 7.5 on Arena-Hard)
  without substantially longer responses.
---

# LIT-tmpkfr5a: SimPO: Simple Preference Optimization with a Reference-Free Reward
