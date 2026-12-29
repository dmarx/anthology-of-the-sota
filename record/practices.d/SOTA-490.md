---
number: 490
status: Proposed
formerly:
- SOTA-tmp2hhe0
promote_when: >-
  A controlled comparison above 1B parameters, more than one seed per arm,
  of the normalisation choices a delta-rule layer can make: L2-normalised
  keys and queries against sum-normalised ones, and each with and without
  an output denominator, scored on language-modelling loss and on recall.
  What would not satisfy it: another model that uses L2 normalisation
  without ablating it, which is adoption, or a stability anecdote with no
  run shown.
consensus: unreplicated
consensus_note: >-
  Each half has one controlled measurement from one group. Schlag et al.
  (LIT-900) ablated the output denominator at 90M; Yang et al.
  (LIT-195) ablated sum against L2 normalisation at 340M. Both
  groups normalise the keys and drop the denominator, and Gated DeltaNet
  (LIT-137) keeps L2-normalised keys and queries, but that is adoption, not
  evidence (DP-005).
title: "Normalise a delta-rule layer's keys and queries to unit L2 norm, and do not divide its output by a running denominator"
short_label: "L2-norm delta-rule keys"
version: 1
tags:
- attention-techniques
- model-stability
- model-architecture
date: '2026-12-10'
source:
# LIT-900 normalises the feature-mapped keys and queries (by their
# sum), reports that the language models diverged without it, and ablates
# the output denominator (Table 3) and its effect when the state is carried
# across segments (Table 4). LIT-195 replaces the sum with the L2 norm and
# ablates the two at 340M (its Table 1, bottom).
- LIT-900
- LIT-195
introduced_by:
# Normalising the keys and queries instead of the output is Schlag et al.'s
# §4.2, which proposes it as the replacement for the denominator. The L2
# form, which is what the title says, is Yang et al.'s.
- LIT-900
- LIT-195
implementations: []
summary: >-
  Schlag et al. (2021), [LIT-900](../literature.d/LIT-900.md), and Yang et al. (2024), [LIT-195](../literature.d/LIT-195.md).
  A delta-rule layer needs its keys normalised: Schlag et al.'s language
  models diverged without it. Its output does not need the running
  denominator linear attention inherited: removing it improved test
  perplexity by 0.1 and 0.6 at 90M, and it was needed for a carried state.
  L2 normalisation beat the original sum normalisation by 3.1 WikiText
  perplexity at 340M. One run per arm throughout.
---

# SOTA-490: Normalise a delta-rule layer's keys and queries to unit L2 norm, and do not divide its output by a running denominator

## What to do

In a linear-attention layer that writes with the delta rule ([SOTA-135](SOTA-135.md)):

1. Normalise each feature-mapped key and query to unit L2 norm before the
   read and the write.
2. Read the output as `y = S q`, with no running normaliser
   `z = Σ φ(k)` and no division by `z · φ(q)`.

The original form of the first step divided each key and query by the sum
of its components (*sum normalisation*). It is dominated by the L2 form and
is kept below for the contrast.

## Why

**Without normalising the keys, the layer diverged.** [LIT-900](../literature.d/LIT-900.md)
introduced the delta rule for linear attention with the keys and queries
divided by the sum of their feature-mapped components (§4.2, Eq. 29), and
reports that in its WikiText-103 language models sum normalisation "is
used in all cases: the models diverged otherwise" (§6.3). No diverging run
is shown. The reason [LIT-195](../literature.d/LIT-195.md) gives is that the state transition is
I − β k kᵀ, whose one non-unit eigenvalue is 1 − β‖k‖², and keeping it in
[0, 1] needs the key's norm bounded (§3.3).

**L2 normalisation was much better than the sum.** [LIT-195](../literature.d/LIT-195.md) ablated the
choice in a 340M DeltaNet trained on 15B SlimPajama tokens (Table 1,
bottom, one run per row as far as the paper reports). With the same 1+ELU
feature map, replacing the sum (L1) norm with the L2 norm took WikiText
perplexity from 31.12 to 28.03, LAMBADA perplexity from 55.96 to 37.62, the
average over six commonsense tasks from 40.1 to 42.1, and the three recall
tasks from 14.5, 23.9 and 6.2 to 23.8, 28.6 and 13.1 (SWDE, SQuAD, FDA).
The paper reads the L2 form as making I − k kᵀ a projection at β = 1,
erasing one direction and keeping the other d − 1.

**The output denominator did not help, and with a carried state it was in
the way.** [LIT-900](../literature.d/LIT-900.md) argued that the accumulator `z` "always grows with
the number of steps, and may result in instability", and that for the
delta rule it does not balance the write and remove terms (§4.2, Appendix
A.2). Its Table 3 ablates it in the 90M Delta Net (medium configuration,
one run per cell): test perplexity 32.1 with the denominator and 31.5
without when absolute positional encoding is used, 31.2 and 31.1 without
the encoding. When the state was carried across training segments and
evaluated without truncation (Table 4), the authors report that removing
the denominator from the Delta Net "was crucial ... since the accumulator
blows up", and the model reached 29.4 test perplexity. The run with the
denominator is not shown.

## Conditions

**The denominator half is small and single.** The Table 3 differences,
0.1 and 0.6 test perplexity at 90M, are one run each and of a size a
second seed could move. What makes the instruction more than a preference
is the stated blow-up with a carried state, which is asserted, not shown.

**The sum rule is the other way round.** For a Linear Transformer with the
additive write and a carried state, removing the denominator made a broken
model worse: over 260 test perplexity with it, over 1600 without
([LIT-900](../literature.d/LIT-900.md), Table 4). Both are failures, so this is no reason to keep a
denominator in an additive layer, only a reason not to read the delta-rule
result as being about linear attention in general.

**The L2 comparison is at 340M on 15B tokens**, with the 1+ELU feature
map. The production DeltaNet in [LIT-195](../literature.d/LIT-195.md) uses SiLU, and the L2/SiLU pairing
is not separately ablated against sum normalisation.

**Normalising keys is not the same as bounding β.** With L2-normalised
keys, β in [0, 1] keeps the transition's eigenvalue in [0, 1]. The
negative-eigenvalue extension Olmo Hybrid uses ([SOTA-135](SOTA-135.md)) doubles β on
top of L2 keys so the eigenvalue can reach −1; that is a separate
decision.

## Source

Schlag, Irie and Schmidhuber (2021), [LIT-900](../literature.d/LIT-900.md) — the delta rule, sum
normalisation and the denominator ablation. Yang et al. (2024), [LIT-195](../literature.d/LIT-195.md) —
DeltaNet, the L2 ablation.

## Known implementations

- DeltaNet ([LIT-195](../literature.d/LIT-195.md)) and Gated DeltaNet ([LIT-137](../literature.d/LIT-137.md)) use L2-normalised keys
  and queries with no output denominator
