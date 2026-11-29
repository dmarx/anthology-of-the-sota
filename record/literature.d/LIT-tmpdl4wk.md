---
status: Deferred
status_note: seeded from the abstract on 2026-11-28; not read. Filed as a gap found while
  surveying the record for ways to steer text generation with a learned critic
title: Self-Rewarding Language Models
version: 1
tags:
- adaptation-and-tuning
- analysis-and-evaluation
date: '2026-11-28'
published: '2024-01-18'
arxiv: '2401.10020'
doi: 10.48550/arXiv.2401.10020
first_author: Yuan
keywords:
- self-rewarding
- llm-as-judge
- iterative-dpo
implementations: []
summary: Yuan et al. (2024), [ARXIV-2401.10020](https://arxiv.org/abs/2401.10020). The model being trained rewards itself through
  LLM-as-a-judge prompting, in rounds of iterative DPO, so the reward is not a frozen model
  trained on human preferences. Reports that both instruction following and the model's ability
  to judge improve over three iterations on Llama 2 70B, with results above several frontier
  systems on AlpacaEval 2.0. A loop with no human labels after the seed data.
---

# LIT-tmpdl4wk: Self-Rewarding Language Models
