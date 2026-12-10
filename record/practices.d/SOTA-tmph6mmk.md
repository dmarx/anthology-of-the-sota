---
status: Proposed
promote_when: >-
  A group other than SpecDiff-2's comparing K > 1 selected drafts against
  the best single draft, with the drafter temperature tuned for each arm
  separately, in tokens per second with the verifier's extra cost
  measured, at batch 1 and at least one larger batch, with more than one
  run per cell. What would not satisfy it: a gain measured against a
  single draft at a temperature chosen to suit the multi-draft arm, which
  is Figure 5's headline; or a gain at batch 1 alone, where the verify
  budget is free.
consensus: unreplicated
consensus_note: >-
  One group (SpecDiff-2, LIT-tmp3f6sn), one figure, two verifiers, read
  from the plot, single runs, batch 1. The gain over the best single draft
  (about 6%) is of the order a single run's noise could produce. No other
  paper in the record selects among sampled one-pass drafts.
title: "With a drafter that gives per-position marginals in one pass, sample several drafts and let the target pick the one it expects to accept furthest before verifying, tuning the drafter's temperature with the number of drafts"
version: 1
tags:
- inference-optimization
- generative-modeling
date: '2026-12-10'
source:
# LIT-tmp3f6sn (SpecDiff-2) Figure 5 measures speedup against the number
# of drafts K at three drafter temperatures on two verifiers.
- LIT-tmp3f6sn
introduced_by:
# SpecDiff-2 (2025) introduces self-selection for diffusion drafters.
# Verifying several candidate continuations in one pass is older (draft
# trees, SOTA-tmp4ix89); choosing one whole sampled draft by the target's
# expected streak first appears here in the record.
- LIT-tmp3f6sn
extends:
- SOTA-227
implementations: []
summary: >-
  Sandler et al. (2025), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md). One denoising pass gives a block of
  per-position marginals, so sampling K drafts from them costs almost
  nothing. SpecDiff-2 scores all K drafts in one target pass with a tree
  mask, picks the one with the highest expected accepted streak, and
  verifies it. At K = 8 on Math500, speedup rose about 16% over a single
  draft at drafter temperature 2.0 on Qwen2.5-14B and 72B, but only about
  6% over the best single-draft temperature, and not at all at temperature
  0.1. Read from one plot, single runs, batch 1, verifier overhead
  asserted.
---
<!-- inactive-ok-file: SOTA-tmpo8yhr, SOTA-tmprdsf8 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmph6mmk: With a drafter that gives per-position marginals in one pass, sample several drafts and let the target pick the one it expects to accept furthest before verifying, tuning the drafter's temperature with the number of drafts

## What to do

When the drafter for [SOTA-227](SOTA-227.md)'s decoding fills its block in one pass and
returns a marginal for every position (a diffusion drafter,
[SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)), at batch 1:

1. Sample K drafts from the marginals, at a drafter temperature high
   enough that they differ.
2. Run the target once over all K drafts as a tree, and compute for each
   draft its expected accepted streak: the sum over positions m of the
   product of the target's probabilities of the drafted tokens up to m.
3. Keep the draft with the largest expected streak and verify it, with a
   rule that is exact for a draft not sampled from the drafter's `q`
   (below).
4. Tune the drafter temperature together with K. More drafts help only if
   the temperature makes them diverse, and a high temperature hurts a
   single draft.

## Why

**Extra drafts are nearly free for a one-pass drafter.** An autoregressive
drafter pays a serial pass per token per draft. A drafter that emits all
marginals at once can be sampled K times at no further drafting cost
([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md), §5.2), so the only price is the verifier's wider pass.

**The gain is real at high temperature and small at the best single
setting.** SpecDiff-2's Figure 5 measures speedup on Math500 against K = 1,
2, 4, 8 at drafter temperatures 0.1, 1.0 and 2.0, read from the plot to
about ±0.03×:

| verifier | temperature | K = 1 | K = 8 |
|---|---|---|---|
| Qwen2.5-72B | 0.1 | 4.35× | 4.34× |
| Qwen2.5-72B | 1.0 | 4.23× | 4.45× |
| Qwen2.5-72B | 2.0 | 3.98× | 4.61× |
| Qwen2.5-14B | 0.1 | 3.35× | 3.35× |
| Qwen2.5-14B | 1.0 | 3.37× | 3.58× |
| Qwen2.5-14B | 2.0 | 3.07× | 3.58× |

At temperature 2.0, eight drafts add 16–17% over one; that is the paper's
"up to +20%" (§7.3). But temperature 2.0 is the worst single-draft setting,
and against the best single draft at each size (4.35× and 3.37×) the best
eight-draft setting gains about 6%. At temperature 0.1 the drafts are too
alike to choose between and K does nothing. So the practice is the pairing:
selection only pays with a temperature that would be wrong without it.

## Conditions

**About 6% that matters, from one plot of single runs.** The comparison
that isolates the method, best single draft against best multi-draft
setting, is about 0.2× on two verifiers, read from a figure with no
spread. That is within what one run's noise could produce; treat it as a
direction.

**Batch 1 only, and the verifier's cost is asserted.** The target scores
up to K × γ = 256 tokens per pass (K = 8, γ = 32), which the paper calls
"negligible" without reporting its timers. That is a larger verify budget
than the 60-token trees which fall below plain decoding at concurrency 16
in DFlash's serving measurements ([SOTA-tmprdsf8](SOTA-tmprdsf8.md)). Expect the gain to
reverse under load, and measure it.

**Exactness needs a rule that does not use `q`.** The kept draft is chosen
by the target, so it is not a sample from the drafter's distribution, and
the standard ratio `p/q` does not apply to it. SpecDiff-2 verifies with a
rule that accepts each drafted token with the target's probability `p(x)`
and otherwise resamples from `p` with that token removed, which [SOTA-227](SOTA-227.md)
records as exact for any proposer. The paper does not prove that the
combination it deploys is exact, and it checks no output distribution.

**It is the multi-candidate idea of a draft tree, for a drafter that
cannot branch.** A step-by-step drafter can keep alternatives at each
position and have them verified as a tree ([SOTA-tmp4ix89](SOTA-tmp4ix89.md)). A one-pass
drafter cannot condition later positions on earlier choices, so it samples
whole alternatives instead. No paper here compares the two.

## Source

Sandler et al. (2025), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md) — SpecDiff-2, self-selection and its
measurement.

## Known implementations

-
