---
status: Proposed
promote_when: >-
  A second group holding the drafter fixed and the number of tokens verified
  per cycle matched, comparing a tree grown and kept by path value against
  the best static tree of the same budget (one pruned on calibration data,
  as Medusa's is, not a hand-picked one), with more than one run per arm and
  the hardware and batch size stated. What would not satisfy it: a new
  drafter reporting a speedup with a dynamic tree over EAGLE-2 or over plain
  decoding, which is a claim about that drafter; a comparison against a
  static tree of unstated size; or serving engines shipping the method,
  which is adoption (DP-005).
consensus: unreplicated
consensus_note: >-
  One group (LIT-tmptzjb3), one ablation on one 7B target, and a headline
  comparison whose tree budgets are not matched. Partly dynamic trees came
  first: BiLD and Kangaroo stop on low confidence, neither in the record,
  and GliDe with CaPE (LIT-tmpji3pi, registered and not read) adds
  candidates where the drafter is unsure. Later drafter papers run the
  method as their baseline, EAGLE-3 (LIT-185) and DFlash's EAGLE-3 tree
  among them, which is adoption and not a second measurement of the tree.
title: "Shape a draft tree per context by the drafter's path confidence, not by a fixed template"
version: 1
tags:
- inference-optimization
date: '2026-12-10'
source:
# LIT-tmptzjb3 (EAGLE-2) is the method and the only measurement: the same
# drafter under a static and a per-context tree, and the ablation that puts
# the gain on ranking by path value. LIT-tmpxdztf (EAGLE) is the static-tree
# baseline and what a tree buys over a chain with that drafter. LIT-tmpjf0g5
# (Medusa) builds its static tree by the same path-product criterion
# averaged over a calibration set, and shows that criterion beating trees
# four times its size.
- LIT-tmptzjb3
- LIT-tmpxdztf
- LIT-tmpjf0g5
introduced_by:
# EAGLE-2 (2024) is the first to choose the whole tree per context from the
# drafter's confidences. Partly dynamic trees predate it: BiLD and Kangaroo,
# not in the record, and GliDe with CaPE (LIT-tmpji3pi), which expands a
# single draft with extra candidates rather than shaping a whole tree.
- LIT-tmptzjb3
extends:
- SOTA-227
- SOTA-tmp4ix89
implementations: []
summary: >-
  A static draft tree spends its verify budget on the same positions in
  every context. EAGLE-2 ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)) keeps EAGLE's drafter unchanged and grows
  the tree where the product of the drafter's confidences along the path is
  highest, then verifies the top 48–60 nodes. Against EAGLE's static tree,
  MT-bench speedup rises 16–39% at temperature 0, with the budgets
  unmatched. The ablation says the active ingredient is the path product: a
  tree grown on local confidence is no faster than the static one. One
  group, batch 1, exact only at temperature 0 as far as the record shows.
---
<!-- inactive-ok-file: LIT-tmpji3pi, LIT-tmpudcfc, SOTA-229, SOTA-tmpo8yhr, SOTA-tmprdsf8 — Proposed; cited as related practices, not for their claims -->

# SOTA-tmpbhwv4: Shape a draft tree per context by the drafter's path confidence, not by a fixed template

## What to do

When you verify a tree of drafts in one target pass ([SOTA-227](SOTA-227.md)'s rule,
applied over a tree), with an autoregressive drafter that reports a
probability for each token it drafts:

1. Give every drafted node a **value**: the product of the drafter's
   confidences along its path from the root. It estimates the chance that
   the node survives verification, since a node is accepted only if all its
   ancestors are.
2. At each drafting step, expand only the top-k nodes of the newest layer
   by value, in one drafter pass with a tree attention mask
   ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md) uses k = 10 and depth 6).
3. After the last step, rerank **all** drafted nodes by value and send the
   top m to the target as one tree (m = 60, 50 and 48 for 7–8B, 13B and
   70B targets in the paper). A child's value never exceeds its parent's,
   so the top m form a connected tree.

Rank by the path product, not by each token's own confidence: that
difference, not the tree being dynamic, is where the measured gain sits.
Check on your own traffic that the drafter's confidence tracks acceptance
before trusting it.

## Why

**A fixed tree assumes acceptance depends on position; it also depends on
context.** On Vicuna 7B with Alpaca prompts, acceptance at a given tree
position varies widely ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md), §3.1, Figure 5), and EAGLE's drafter
is calibrated: tokens drafted with confidence below 0.05 are accepted about
4% of the time, those above 0.95 about 98% (§3.2, Figure 6, the only two
bins the text gives). If confidence tracks acceptance, the drafter already
knows at drafting time which branches are worth the target's attention. In
the paper's example, "10+2=" gets one candidate and "10+2" gets two.

**The same drafter, reshaped, is faster.** [LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md) leaves EAGLE's drafter,
its training and the verification stage untouched (§4; released weights for
Vicuna and LLaMA2-Chat, drafters it trained itself for LLaMA3-Instruct), so
the drafter is held fixed and only the tree changes. On MT-bench at
temperature 0, speedup over Hugging Face decoding goes from 2.90× to 3.62×
on Vicuna 7B, 3.07× to 4.26× on Vicuna 13B, 2.78× to 3.43× and 3.03× to
4.21× on LLaMA2-Chat 7B and 13B, 3.01× to 3.51× on LLaMA2-Chat 70B, and
2.72× to 3.46× and 2.83× to 3.29× on LLaMA3-Instruct 8B and 70B (Tables
1–2): +16% to +39%, smallest at 70B. At temperature 1 on four 7–13B
targets the margin is +43% to +64% (2.13–2.68× to 3.05–3.92×). EAGLE-2 is
fastest in all 48 cells of its six-task table.

**What the headline does not isolate, the ablation partly does.** EAGLE's
static tree is hand-picked "based on intuition" and its size is not given
in either paper ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), Appendix A.1), so the 16–39% mixes the shape
with a possibly larger budget. [LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)'s Table 3 compares dynamic
variants on Vicuna 7B at temperature 0, presumably at EAGLE-2's own budget
(the paper does not say otherwise): growing the tree on each token's own
confidence with no reranking gives 2.81× (MT-bench) and 2.85× (GSM8K),
no faster than EAGLE's static tree on the same model (2.90×, τ 3.94
against 3.92); growing it on path value gives 3.48× and 3.50×; adding the
final rerank gives 3.62× and 3.63×. Path value is worth +24% and +23%, the
rerank about 4% on top. So "dynamic" alone buys nothing here. Ranking by
the path product does.

**The path product was already the right criterion for a static tree.**
Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)) builds its static tree by the same rule, averaged over
data: it measures each head's top-i accuracy on a calibration set, scores a
path by the product of its nodes' accuracies, and adds nodes greedily up to
64 at depth 4 (§2.3.3, Appendix C). That pruned 64-node tree accepts more
per step than random dense trees of 256 nodes (Figure 4, plotted values
only), and the tree is most of Medusa's gain (Table 3: heads alone about
1.5×, about 2.2× with the pruned tree). EAGLE-2's step is to compute the
same product per context from the drafter's live confidences instead of
once from calibration statistics. No paper here compares the two with the
budget matched.

**And a tree is worth having at all over a chain.** With EAGLE's drafter at
batch 1 and temperature 0, a tree raises τ by 0.62–0.75 and speedup by
about 0.3–0.5 over chain drafting, which gives 2.3–2.7× ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md),
Table 5, six targets on MT-bench). That is the baseline the per-context
shape then improves on.

## Conditions

**Exact at temperature 0; at temperature 1 the record has no rule.** A
tree kept by top-k on value is a deterministic selection, not a sample from
the drafter, and [SOTA-227](SOTA-227.md)'s guarantee needs each drafted token to be a
sample from the `q` in the ratio. [LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md) calls the method "provably"
lossless, cites the proof for a chain of sampled tokens, states no
multi-candidate rule for its tree, and runs no quality check. EAGLE's tree
recursion ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)) is attributed to SpecInfer ([LIT-tmpudcfc](../literature.d/LIT-tmpudcfc.md)) and not proved there, and
Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)) does not describe how rejection sampling runs over its
tree. The temperature-1 speedups are therefore speedups of a sampler whose
output distribution the record cannot vouch for. Under sampling, use this
only with a verification rule you can show is exact for a selected tree.

**Batch 1, and a large verify budget is the first thing to lose under
load.** No batch size is stated; batch 1 is the evident setting. EAGLE-2
verifies 48–60 tokens a cycle, and Medusa's 64-node tree already costs
1.18–1.27× a plain decoding step at batch 1 ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Table 1). DFlash
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 5) ran EAGLE-3 with a 60-token tree at EAGLE-2's
budget and top-k for an 8B target in SGLang: it falls below 1× at
concurrency 16 and to 0.5–0.6× at 32, where a 10-token tree holds
0.9–1.2×. EAGLE itself drops its tree at batch 7 ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)). Above
batch 1, shrink m or measure; the per-context shape has never been tested
there.

**The calibration is shown once.** One target (Vicuna 7B), one dataset
(Alpaca), plotted, with two bins quoted. Not for the 13B, 70B or LLaMA3
drafters the method also runs on, not on code, not at temperature 1. The
method degrades toward the local-confidence arm if confidence stops
tracking acceptance; check it on your traffic.

**The headline is not budget-matched and not well reported.** EAGLE's
static tree size is not given, and neither are the hardware, the batch
size, the generation length or the number of runs. At 13B the speedup
gain outruns the acceptance gain (τ up 1.21×, speedup up 1.39× on Vicuna
13B), which a larger tree cannot explain and suggests the two arms differ
in something besides the tree. Carry the ablation's +24%, one target, as
the controlled number.

**It needs a drafter with per-token confidences and several passes.** The
tree is grown step by step from an autoregressive drafter's outputs, and
EAGLE-2's "no extra training" still presumes an EAGLE drafter trained for
the target. A drafter that fills its block in one pass ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md))
verifies a chain and is a different trade; comparisons between the two
compare a tree against a chain as well as two drafters. Whether EAGLE-3's
reported 1.4× over EAGLE-2 ([SOTA-229](SOTA-229.md)) was measured on the same dynamic
tree is not settled in the record.

The tree this practice shapes is filed on its own as [SOTA-tmp4ix89](SOTA-tmp4ix89.md) (a tree rather than a chain at batch 1, the last paragraph of Why), and this practice extends it: it keeps the tree and changes only how its shape is chosen, and how far to shrink the verify budget under load is [SOTA-tmprdsf8](SOTA-tmprdsf8.md).

## Source

Li et al. (2024), [LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md) — EAGLE-2, the method and its measurement.
Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE, the drafter and the static-tree baseline.
Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa, the static tree pruned by path accuracy.

## Known implementations

- The EAGLE repository (github.com/SafeAILab/EAGLE). Engine support is
  adoption, not evidence ([DP-005](../../docs/design-principles.md#dp-5)).
