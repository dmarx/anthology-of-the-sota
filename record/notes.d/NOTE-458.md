---
number: 458
status: Skimmed
formerly:
- NOTE-tmp1v7jo
paper: LIT-919
title: 'Neural Combinatorial Optimization with Reinforcement Learning'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for one question. Appendix A.2 bounds the pointer network's logits as C · tanh(u) to control the output distribution's entropy for exploration; the RL runs clip to [−10, 10] and the authors report marginal gains.
---
<!-- pattern-ok-file: retired-citations LIT-919, SOTA-564 — Deferred; cited as related work, its status noted where it bears -->

# NOTE-458: Neural Combinatorial Optimization with Reinforcement Learning

*What was read: the abstract, the "RL pretraining" paragraph of §5
(Experiments), and Appendix A.2 (Improving exploration) with the end of
A.1 on glimpses, as extracted text. Also the section headings. Not read:
the architecture (§3) and policy-gradient (§4) sections, the results
tables, §6 on KnapSack and the rest of the appendix. Read on 2026-12-10 to
check what Gemma 2 cites it for, against [SOTA-564](../practices.d/SOTA-564.md).*

## Contribution

Not assessed beyond the abstract, which is on [LIT-919](../literature.d/LIT-919.md).

## Key insight

For the question read: bounding a policy's logits with a scaled tanh
bounds the sharpness of its output distribution, which keeps it exploring.

## Key results

- In the RL pretraining runs, clipping the logits to [−10, 10] with a tanh
  "helps with exploration and yields marginal performance gains" (§5). No number is attached in the paragraph read.

## Claims

Not filled: this is a skim.

## Method

Appendix A.2 gives two changes to the pointing distribution
A(ref, q) = softmax(u):

- Softmax temperature: softmax(u / T), with T = 1 during training.
- Logit clipping: softmax(C · tanh(u)), where C controls the range of the
  logits and hence the entropy of A.

Both act on the pointer's attention logits, which are the policy's output
distribution over the next city. A.1 adds that glimpsing more than once
with the same parameters barely helped.

## Bearing on the record

- [SOTA-564](../practices.d/SOTA-564.md) (bound the attention logits and the final output logits
  with a tanh soft-cap) records that Gemma 2 ([LIT-883](../literature.d/LIT-883.md)) cites this paper for
  the cap. The function is the same; the use is narrower: one cap, on one
  output distribution that is also an attention, for exploration under RL,
  not on every attention layer for stability. The practice's origin stays
  [LIT-883](../literature.d/LIT-883.md). Nothing read here is evidence about the practice's claim.

## Limitations

Not assessed. The gain from clipping is described, not quantified, in the
paragraph read.

## Open questions

- Is there an ablation of logit clipping in the results tables?
