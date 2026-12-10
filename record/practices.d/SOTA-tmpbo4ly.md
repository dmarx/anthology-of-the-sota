---
status: Proposed
promote_when: >-
  A comparison of linear interpolation against the other relaxations in
  use (Cactus, Leviathan-style lenience functions, Medusa's typical
  acceptance) at matched speed, on downstream accuracy, with repeated runs
  and error bars, on more than one drafter-verifier pair. What would not
  satisfy it: a further proof of per-token optimality, which is already
  here and is about total variation rather than accuracy, or a frontier
  drawn with linear interpolation alone.
consensus: unreplicated
consensus_note: >-
  The optimality result is one paper's (LIT-tmpu956o), and it is a proof.
  The rule itself is older: the authors trace it to collaborative decoding,
  linear interpolation and dynamic ensemble verification, none of which is
  in the record. The record's other lossy rules, Medusa's typical
  acceptance (LIT-tmpjf0g5) and DistillSpec's lenience functions
  (LIT-tmpjaeqc), are different rules, used without reference to this one.
title: 'If you relax speculative acceptance, interpolate the target toward the draft, (1−λ)p + λq: among relaxations fixed before the draft token is seen, it accepts most under a total-variation budget'
version: 1
tags:
- inference-optimization
date: '2026-12-10'
source:
# LIT-tmpu956o proves the per-token optimality (Theorem 1, Appendices A
# and B) and reports linear-acceptance frontiers as "qualitatively
# similar" to a KL-budget rule (Figures 7b, 8b).
- LIT-tmpu956o
introduced_by:
# The instruction to prefer this rule *because* it is optimal is first
# stated here; the rule predates it under other names, outside the record.
- LIT-tmpu956o
extends:
- SOTA-227
implementations: []
summary: >-
  Zorel et al. (2026), [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Theorem 1. If the relaxed target may
  sit at most ε from the verifier p in total variation and is chosen before
  the draft token is seen, (1−λ)p + λq with λ = ε / D_TV(p, q) gives the
  highest acceptance, 1 − D_TV(p, q) + ε, and the accept-reject rule then
  samples exactly from that mixture. Proved per position. Not tested
  against other relaxations at matched speed, and the paper's own main
  figures use a different rule.
---
<!-- inactive-ok-file: SOTA-tmp4f8ed, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpbo4ly: If you relax speculative acceptance, interpolate the target toward the draft, (1−λ)p + λq: among relaxations fixed before the draft token is seen, it accepts most under a total-variation budget

## What to do

Only once you have decided to give up exactness ([SOTA-227](SOTA-227.md) is exact, and
for a drafter trained on its target the evidence says to stay there):

1. At each drafted position, replace the verifier's distribution p in
   [SOTA-227](SOTA-227.md)'s accept-reject rule with p̃ = (1−λ)p + λq, where q is the
   vector the draft token was sampled from.
2. Accept the token with probability min(1, p̃(x)/q(x)); at the first
   rejection resample from the normalised positive part of p̃ − q, exactly
   as in the lossless rule.
3. Choose λ, or a per-token budget ε with λ = ε / D_TV(p, q), by measuring
   accuracy on your task, not by the budget's size.

## Why

**It is the per-token optimum within its class.** Zorel et al.
([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Theorem 1, proved in Appendix A and for any norm in
Appendix B) show that for a fixed prefix and a budget 0 ≤ ε ≤ D_TV(p, q),
no relaxed target chosen before the draft token is seen can accept more
often than the linear mixture, which reaches 1 − D_TV(p, q) + ε. Total
variation is a metric, so the shortest path from p toward q is the
straight line.

**You know what you are sampling from.** The relaxed target is a
distribution, so the accept-reject rule returns exactly p̃ at that
position, and its distance from the verifier is ε by construction. λ = 0
is [SOTA-227](SOTA-227.md)'s lossless rule and λ = 1 samples the draft.

**In practice it behaved like the alternative.** The paper's frontiers
with linear acceptance ([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Figures 7b and 8b) are described as
"qualitatively similar" to those with a modified Cactus rule, a KL-budget
relaxation applied after the token is seen; on a shared Qwen3-8B verifier
all five drafters were swept with linear acceptance (Figure 5). That is
the whole empirical record for the rule, and it is plots without numbers.

## Conditions

**The optimality is about total variation per token, not accuracy.** The
theorem bounds acceptance under a per-token TV budget. §3.3 says it is
"not obvious" how that distance translates to downstream quality, and no
paper here compares linear interpolation with another rule on accuracy at
matched speed.

**The class excludes rules that look at the token.** Cactus raises the
drafted token's probability after seeing it, under a KL budget, and Medusa's
typical acceptance ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)) and DistillSpec's lenience functions
([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md)), which inflate p inside the acceptance ratio, are not
relaxed targets fixed in advance either. The theorem says nothing about
them, so "optimal" here does not mean better than they are. On GSM8K
DistillSpec found its linear lenience p/ε stayed near full quality and
full latency even at ε = 10⁻⁵ while an exponential one spanned the range
on a worse frontier (Figure 5b), which shows how differently relaxations that sound alike
can behave.

**Per position only.** The authors say the bound is "not trivially
extendable" to the joint distribution over a block (§2), so a
sequence-level budget is not controlled by setting a per-token one.

**For a drafter trained on its target, do not relax at all.** On DFlash
and DSpark, leniency bought little speed for most of the accuracy
([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Figure 5, read from the plot; [SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)). Where
relaxing does pay, with a general-purpose diffusion drafter, sweep it
together with the drafter's denoising steps ([SOTA-tmp4f8ed](SOTA-tmp4f8ed.md)).

## Source

Zorel et al. (2026), [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md) — Speculative Diffusion is a Tale of Two
Tradeoffs, Theorem 1. The reading is [NOTE-tmpw841k](../notes.d/NOTE-tmpw841k.md).

## Known implementations

-
