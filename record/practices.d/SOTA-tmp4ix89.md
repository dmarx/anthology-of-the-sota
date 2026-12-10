---
status: Active
consensus: emerging
consensus_note: >-
  Two independent groups compared a tree with a chain from the same
  drafter at batch 1 and found the tree faster: EAGLE (LIT-tmpxdztf, six
  targets) and Medusa (LIT-tmpjf0g5, one ladder of techniques). A third,
  DFlash (LIT-tmpeien5), found a 60-token tree faster than a 16-token one
  for the same EAGLE-3 drafter at batch 1. Tree verification is the
  default in the drafters that followed (EAGLE-2, EAGLE-3, Medusa), which
  is adoption. Drafters that fill a block in one pass verify a chain, so
  the field is not uniform. All single runs, greedy.
title: "At batch 1, draft a tree of candidates and verify it in one tree-attention pass rather than a single chain"
version: 1
tags:
- inference-optimization
- attention-techniques
date: '2026-12-10'
source:
# LIT-tmpxdztf (EAGLE) Table 5 and Figure 7: the same drafter verifying a
# chain and a tree, six targets. LIT-tmpjf0g5 (Medusa) Table 3 and Figure 4:
# heads with and without tree attention, and a pruned tree against larger
# dense ones. LIT-tmpeien5 (DFlash) Table 1: one drafter at two tree sizes.
- LIT-tmpxdztf
- LIT-tmpjf0g5
- LIT-tmpeien5
introduced_by:
- LIT-tmpudcfc
extends:
- SOTA-227
implementations: []
summary: >-
  A chain draft is lost from its first rejected token; a tree keeps
  several candidates at each depth and the target scores all of them in
  one pass under a tree attention mask. With EAGLE's drafter, greedy, on
  six targets, the tree added 0.62–0.75 accepted tokens per cycle and about
  0.3–0.5 to the speedup over chain drafting ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)). Medusa's heads
  went from about 1.5× without tree attention to about 2.2× with a pruned
  tree ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)). Batch 1, single runs; the verify pass costs more
  than a decoding step, so the tree has to be sized, and under load it
  shrinks ([SOTA-tmprdsf8](SOTA-tmprdsf8.md)).
extended_by:
- SOTA-tmpbhwv4
- SOTA-tmprdsf8
---
<!-- inactive-ok-file: LIT-tmpudcfc, SOTA-tmpbhwv4, SOTA-tmpo8yhr, SOTA-tmprdsf8 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp4ix89: At batch 1, draft a tree of candidates and verify it in one tree-attention pass rather than a single chain

## What to do

When you serve one stream at a time with [SOTA-227](SOTA-227.md)'s draft-and-verify loop
and a drafter that proposes tokens step by step:

1. At each draft step keep more than one candidate where the drafter is
   unsure, so the draft is a tree rather than a single sequence.
2. Flatten the tree and score every node in **one** target pass, with an
   attention mask under which each node sees only its own ancestors.
3. Accept the longest path that survives verification.

Size the tree to the hardware: the gain comes from spending idle arithmetic,
and a tree larger than that buys acceptance at the cost of speed. Prune it
by the probability that each node survives (as Medusa does from calibration
data, and [SOTA-tmpbhwv4](SOTA-tmpbhwv4.md) does per context), not by a dense template.

## Why

**A chain wastes the rest of the draft at its first rejection.** If the
drafter's top choice at some position is wrong, everything after it is
discarded. A tree carrying the second and third choices there can still
extend the accepted prefix, and since the target scores the whole tree in
one pass, the number of serial target runs does not grow. The arrangement
is SpecInfer's ([LIT-tmpudcfc](../literature.d/LIT-tmpudcfc.md)): it first had small models draft a token tree
and the LLM verify every node of it in one pass, under a causal mask that
lets each token attend only to its ancestors, and EAGLE credits its tree
verification to it.

**The same drafter is faster with a tree, in two groups' hands.** EAGLE
([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), Table 5) held its drafter fixed and verified a chain and its
fixed tree on MT-bench at temperature 0: τ rose from 3.20 to 3.94 on Vicuna
7B, 3.23 to 3.98 on 13B, 2.97 to 3.68 on 33B, and 3.00 to 3.62, 3.18 to 3.90
and 3.12 to 3.81 on LLaMA2-Chat 7B, 13B and 70B, +0.62 to +0.75 in all six.
The speedup rose by about 0.3–0.5 (Figure 7, as the text summarises it),
from the 2.3–2.7× that chain drafting already gave. The paper notes the
speedup gains less than τ does because a tree adds tokens to each pass
without adding passes. Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Table 3) reports the same
ladder for its heads: about 1.5× without tree attention, about 1.9× with
it, and about 2.2× with a tree pruned on calibration data.

**At batch 1 a larger tree helped a third time.** DFlash ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md),
Table 1) ran the same EAGLE-3 drafters for Qwen3-4B and 8B in the
Transformers backend on H200s, at batch 1, with trees of 16 and 60 tokens:
the 60-token tree averaged 2.08× and 2.02× against 1.81× and 1.76×
at temperature 0. That is tree size, not tree against chain, but it is the
same direction from another group.

**But bigger is not better without limit, even at batch 1.** Medusa's
Figure 4 plots randomly sampled dense trees up to 256 nodes against pruned
sparse ones: the pruned 64-node tree accepted more per step than dense
trees of 256, and tokens per second fell as the number of candidates grew,
because the verify pass becomes compute-bound. Its 64-node tree already
costs 1.18–1.27× a plain decoding step (Table 1). Read from plots; values
not tabulated.

## Conditions

**Batch 1, and the tree is the first thing to shrink under load.** All the
tree-against-chain evidence is at batch 1, where the target's arithmetic is
idle. As concurrency grows, the extra tokens compete with real work.
EAGLE chose to drop its tree at batch 7 ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), §4.4), and DFlash's
serving table finds a 60-token tree behind a 10-token one from concurrency
8 on. That half of the instruction has its own document, [SOTA-tmprdsf8](SOTA-tmprdsf8.md),
because its evidence is one measurement.

**Exact at temperature 0; under sampling it needs a tree rule.** [SOTA-227](SOTA-227.md)'s
guarantee is proved for a chain. Verifying a tree under sampling needs a
multi-candidate acceptance rule, which EAGLE attributes to SpecInfer and
does not prove (SpecInfer, [LIT-tmpudcfc](../literature.d/LIT-tmpudcfc.md), states one and claims a proof,
which nobody here has read), and which neither Medusa nor EAGLE-2 states. A tree chosen
by top-k on the drafter's confidence is a deterministic selection, not a
sample. All the measurements above are greedy.

**Fixed trees, single runs.** EAGLE's tree was picked "based on
intuition" and its size is not given; Medusa's is pruned on calibration
data. No paper in the record compares a tree with a chain at a matched
number of verified tokens, or reports more than one run.

**It needs a drafter that drafts step by step with alternatives.** A
drafter that fills its whole block in one pass ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)) verifies a
chain; drafting several such blocks and verifying them together is a
different arrangement, which SpecDiff-2's self-selection ([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) is
the one paper in the record to try.

## Source

Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE, tree against chain on six targets.
Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa, tree attention and pruning.
Chen et al. (2026), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) — DFlash, two tree sizes at batch 1.

## Known implementations

- EAGLE, EAGLE-2, EAGLE-3 and Medusa all verify trees. Adoption, not
  evidence ([DP-005](../../docs/design-principles.md#dp-5)).
