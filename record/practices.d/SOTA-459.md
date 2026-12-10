---
number: 459
status: Deferred
formerly:
- SOTA-tmpitgz2
promote_when: A deployment that steers by reranking with a learned critic reports the downstream
  outcome itself — not the critic's score — against an unreranked arm, and separately against
  a generator fine-tuned on the same critic, with the veto signals' rates reported for each.
consensus: unassessed
consensus_note: Assembled from three papers that each support one part; no source tests the
  whole practice. Not assessed against the field.
title: To steer generation with a learned critic, rerank several candidate outputs and veto
  on outcome signals the critic was not trained on, rather than optimizing the generator against
  the critic
version: 1
tags:
- analysis-and-evaluation
- adaptation-and-tuning
- inference-optimization
date: '2026-11-28'
source:
- LIT-389
- LIT-795
- LIT-474
introduced_by:
- LIT-389
---
<!-- inactive-ok-file: SOTA-tmpbng4l — Proposed; cited as related work, its status noted where it bears -->

# SOTA-459: To steer generation with a learned critic, rerank several candidate outputs and veto on outcome signals the critic was not trained on, rather than optimizing the generator against the critic

## Source

Cobbe et al. (2021), [LIT-389](../literature.d/LIT-389.md); Gao, Schulman and Hilton (2022), [LIT-795](../literature.d/LIT-795.md); Chen et al. (2025), [LIT-474](../literature.d/LIT-474.md).

## The practice

[LIT-389](../literature.d/LIT-389.md) introduced verifier-ranked best-of-n: sample several outputs and keep the one a
trained verifier scores highest. [LIT-795](../literature.d/LIT-795.md) measured what optimizing against a learned proxy
costs: the true reward rises and then falls as the policy moves away from where it started,
and best-of-n spends far less of that distance (KL) than RL does for the same selection
pressure — so reranking is the gentler way to push on a proxy. [LIT-795](../literature.d/LIT-795.md) also found that below
about 2,000 comparisons every proxy it trained was near chance, which is the regime a critic
trained on a small record's outcomes is in.

- **Rerank or filter a handful of candidates**; don't fine-tune the generator against the
  critic until the critic is known to beat simple baselines on held-out outcomes.
- **Veto, don't only rank.** Discard a candidate that independent signals — outcomes the
  critic was not trained on — flag, whatever its critic score.
- **Diversify the candidates.** [LIT-474](../literature.d/LIT-474.md) proves best-of-n succeeds exactly when the generator
  puts mass on good rare outputs; a pool of near-duplicates gives a critic nothing to choose.

## Conditions

- Works with a closed generator, since it needs only samples and a scorer.
- Small N while the critic is weak: a near-chance critic selecting from many candidates is
  selecting on noise.

With an exact checker instead of a critic, large N pays; see [SOTA-tmpbng4l](SOTA-tmpbng4l.md).

Measured with an off-the-shelf outcome reward model on GSM8K and MATH, best-of-N peaks between about 10 and 100 samples and is lower at 10,000, for Llama-3 8B and 70B alike ([LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md), Figure 7, read from the plot).

## Why it is Deferred

Filed 2026-11-28 from the design work of luria-lora-feedback-steering (a project that labels Luria-record entries by whether later entries rest on them and steers drafting with a critic trained on that label). It is a design rule, not a measured result: the parts are supported, the combination
is untested.
