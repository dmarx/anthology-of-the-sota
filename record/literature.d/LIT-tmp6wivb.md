---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as a method a filed model report names; not read
title: 'BOND: Aligning LLMs with Best-of-N Distillation'
version: 1
tags:
- adaptation-and-tuning
- inference-optimization
- reinforcement-learning
date: '2026-12-10'
published: '2024-07-19'
arxiv: '2407.14622'
first_author: 'Sessa'
keywords:
- 'RLHF'
- 'best-of-N sampling'
- 'distribution matching'
- 'Jeffreys divergence'
- 'distillation'
implementations:
- 'Gemma 3'
summary: >-
  Sessa et al. (2024), [ARXIV-2407.14622](https://arxiv.org/abs/2407.14622). An RLHF algorithm that trains the policy to match the distribution of best-of-N samples, so that the quality of best-of-N selection is had without paying for N generations at inference. It uses the Jeffreys divergence to balance mode covering and mode seeking, and an iterative form with a moving anchor; the abstract claims it beats other RLHF algorithms on Gemma.
---
<!-- inactive-ok-file: SOTA-tmp9xha2 — Deferred; cited as related work, its status noted where it bears -->

# LIT-tmp6wivb: BOND: Aligning LLMs with Best-of-N Distillation

Pier Giuseppe Sessa, Robert Dadashi, Léonard Hussenot, Johan Ferret, Nino Vieillard, Alexandre Ramé, Bobak Shariari, Sarah Perrin, Abe Friesen, Geoffrey Cideron, Sertan Girgin, Piotr Stanczyk, Andrea Michi, Danila Sinopalnikov, Sabela Ramos, Amélie Héliou, Aliaksei Severyn, Matt Hoffman, Nikola Momchev, Olivier Bachem (2024) — [ARXIV-2407.14622](https://arxiv.org/abs/2407.14622)

## Key takeaways

- Claimed: best-of-N sampling is a simple and strong inference-time
  alignment strategy, and its cost is the N generations.
- Claimed: BOND distils it into the policy by distribution matching,
  pulling the policy's generations toward the best-of-N distribution.
- Claimed: the Jeffreys divergence, a mix of forward and backward KL,
  balances mode-covering against mode-seeking, and an iterative formulation
  with a moving anchor makes it efficient.
- Claimed: on abstractive summarization and on Gemma models, BOND
  outperforms other RLHF algorithms on several benchmarks.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

Best-of-N sampling picks the highest-reward generation among N candidates
and is hard to beat, but it multiplies inference cost. BOND recasts RLHF as
learning a policy whose samples look like best-of-N samples, so the
selection is paid for once in training. The paper studies design choices on
summarization and reports aligned Gemma policies.

## Standing in the record

Registered because the Gemma 3 report ([LIT-868](LIT-868.md)) says its RL fine-tuning
phase is "based on improved versions of BOND, WARM, and WARP", naming this
paper first. `Deferred` because nobody has read it
here, not on merit, and Gemma 3's use is adoption, not evidence ([DP-005](../../docs/design-principles.md#dp-5)).

It is the origin named by [SOTA-tmp9xha2](../practices.d/SOTA-tmp9xha2.md), which files distilling best-of-N into the policy `Deferred` from Gemma 3's adoption; a reading should check whether its comparison with best-of-N sampling uses the same reward model and N, and a judge other than that reward model.
