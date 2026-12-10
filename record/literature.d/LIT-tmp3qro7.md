---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with its parameter guidelines checked for the recommended threshold; not read through, and the skim is on record as NOTE-tmp9qoaa
title: 'Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs'
version: 1
tags:
- inference-optimization
date: '2026-12-10'
published: '2024-07-01'
arxiv: '2407.01082'
first_author: 'Nguyen'
keywords:
- 'min-p sampling'
- 'truncation sampling'
- 'temperature'
- 'creative writing'
- 'text generation'
implementations:
- 'Hugging Face Transformers'
- 'vLLM'
summary: >-
  Nguyen et al. (2024), [ARXIV-2407.01082](https://arxiv.org/abs/2407.01082). Min-p sampling truncates the next-token distribution at a threshold that scales with the top token's probability, so it keeps more candidates when the model is unsure and fewer when it is confident. The abstract claims it improves both quality and diversity over top-p on GPQA, GSM8K and AlpacaEval Creative Writing, for Mistral and Llama 3 models from 1B to 123B, most at high temperatures, and that human raters prefer it.
---
<!-- inactive-ok-file: NOTE-tmp9qoaa, SOTA-tmpgq7al — Proposed/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmp3qro7: Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs

Minh Nhat Nguyen, Andrew Baker, Clement Neo, Allen Roush, Andreas Kirsch, Ravid Shwartz-Ziv (2024) — [ARXIV-2407.01082](https://arxiv.org/abs/2407.01082)

## Key takeaways

- Claimed: top-p (nucleus) sampling struggles to balance quality and
  diversity, especially at higher temperatures, where outputs become
  incoherent or repetitive.
- Claimed: min-p, a dynamic truncation whose threshold is the top token's
  probability times a scaling factor, adapts to the model's confidence.
- Claimed: on GPQA, GSM8K and AlpacaEval Creative Writing, across Mistral
  and Llama 3 models from 1B to 123B parameters, min-p improves both
  quality and diversity, especially at higher temperatures.
- Claimed: human evaluations prefer min-p for text quality and creativity.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

At each decoding step min-p keeps the tokens whose probability is at least
a fixed fraction of the most likely token's probability, renormalizes over
them and samples; the paper recommends a base threshold of 0.05 to 0.1.
The threshold rises when the model is confident and falls
when it is not, which the authors argue suits sampling at high temperature
better than a fixed cumulative mass. The abstract notes adoption by
Hugging Face Transformers, vLLM and other open-source frameworks, which is
adoption, not evidence ([DP-005](../../docs/design-principles.md#dp-5)).

## Standing in the record

Registered because [SOTA-tmpgq7al](../practices.d/SOTA-tmpgq7al.md) (sample RL rollouts with a min-p floor near
10⁻⁵) uses min-p and names this paper as the method's own; the practice's
evidence and origin are ZAYA1-8B's ([LIT-867](LIT-867.md)), whose use for RL rollouts is
its own, so this paper is cited in the practice's body only. `Deferred`
because nobody has read it here, not on merit.

The sections read while registering it are recorded as [NOTE-tmp9qoaa](../notes.d/NOTE-tmp9qoaa.md), `Skimmed`;
that is a skim and not a reading a practice can be sourced from.
