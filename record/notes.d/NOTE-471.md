---
number: 471
status: Skimmed
formerly:
- NOTE-tmp9qoaa
paper: LIT-889
title: 'Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs'
version: 1
date: '2026-12-10'
summary: >-
  Barely skimmed: the abstract and the parameter-selection guidelines only. Min-p keeps tokens with probability at least p_base times the top token's; the authors recommend p_base between 0.05 and 0.1, and higher values only at very high temperature.
---
<!-- pattern-ok-file: retired-citations LIT-889, SOTA-549 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-471: Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs

*What was read: the abstract, the algorithm steps as the text lists them
(scale a base threshold by the top token's probability, keep tokens at or
above it), the implementation note, and the "Parameter Selection
Guidelines" paragraph. A search of the text also showed the experiments
used p_base of 0.05 and 0.1. Not read: the motivation, every experiment,
the human evaluation and the appendices. Read on 2026-12-10 only to check
the threshold before writing it into [SOTA-549](../practices.d/SOTA-549.md).*

## Contribution

Not assessed beyond the abstract, which is on [LIT-889](../literature.d/LIT-889.md).

## Key insight

The truncation threshold should scale with the model's confidence: a
fixed fraction of the top token's probability.

## Key results

Not read.

## Claims

Not filled: this is a skim.

## Method

1. Take the most likely token's probability p_max.
2. Set p_scaled = p_base × p_max, with p_base in (0, 1].
3. Keep the tokens with probability at least p_scaled, renormalize and
   sample.

The authors say it is applied after temperature scaling in the frameworks
that implement it, and the overhead is negligible.

## Recommendations

- **R1** — Use p_base between 0.05 and 0.1 to balance creativity and
  coherence; higher values (0.5 to 0.7 or near 1) can help coherence and
  benchmark scores at very high temperature (parameter-selection
  guidelines). *Strength:* stated, not read against the experiments.

## Bearing on the record

- [SOTA-549](../practices.d/SOTA-549.md) (sample RL rollouts with a min-p floor near 10⁻⁵) uses
  min-p four orders of magnitude below the recommended range, as a floor on
  the extreme tail. This paper says nothing about that regime or about RL,
  as far as was read; the practice cites it for the method only.

## Limitations

Not read.

## Open questions

- Anything in the paper about very small p_base, or about using the
  truncated distribution in training rather than generation.
