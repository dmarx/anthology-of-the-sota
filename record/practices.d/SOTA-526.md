---
number: 526
status: Superseded
formerly:
- SOTA-tmpbi3m6
superseded_by: SOTA-135
status_note: >-
  At 1.3B parameters on 100B tokens, adding a data-dependent decay gate to
  the delta rule lowered WikiText perplexity from 17.71 to 16.42 and raised
  the commonsense average from 52.14 to 55.32 ([LIT-137](../literature.d/LIT-137.md), Table 3, one run
  each), and [SOTA-135](SOTA-135.md) recommends the two together. What is not retired:
  the delta update itself, which [SOTA-135](SOTA-135.md) keeps, and the observation that
  a global decay costs single-key retention, which [LIT-137](../literature.d/LIT-137.md)'s own pass-key
  results show.
consensus: unassessed
consensus_note: >-
  The position was argued once, in an appendix, by the paper that
  introduced the delta rule for linear attention (LIT-900), with no
  experiment. The one measurement against it, LIT-137, is from the group
  that later built the gated rule; Olmo Hybrid (LIT-799) compared the
  gated delta rule only with Mamba-2's decay-only update and is not a
  second test. That models now ship the gate is adoption (DP-005). Nobody
  in the record defends the ungated rule against the gate today.
title: 'Write a linear-attention state with the plain delta rule and no decay gate, so that only the association under the current key changes'
short_label: "Ungated delta rule"
version: 1
tags:
- attention-techniques
- model-architecture
date: '2026-12-10'
source:
# LIT-900, Appendix B: the argument, two orthonormal keys, no
# experiment. Filed for the contrast (DP-003); the position the record
# moved past.
- LIT-900
introduced_by:
- LIT-900
contested_by:
# LIT-137 measured the gated delta rule against the plain one at 1.3B.
- LIT-137
implementations: []
summary: >-
  Schlag et al. (2021), [LIT-900](../literature.d/LIT-900.md), Appendix B. A decay gate shrinks
  every stored association at each write; the delta rule changes only the
  one under the current key, so it should be preferred. An argument with
  two orthonormal keys and no experiment. Superseded by [SOTA-135](SOTA-135.md): at 1.3B
  the gated delta rule beat the plain one ([LIT-137](../literature.d/LIT-137.md)), though the plain rule
  kept single pass-keys better at 2K–8K tokens.
---

# SOTA-526: Write a linear-attention state with the plain delta rule and no decay gate, so that only the association under the current key changes

## What it said

Update a linear-attention layer's fast-weight state with the delta rule,
W ← W + β(v − W k) ⊗ k, and not with a gated rule that multiplies the
whole state by a decay factor at each step. The decay erases what you
wanted to keep; the delta rule edits only what you are overwriting.

## Why it was believed

**The argument.** [LIT-900](../literature.d/LIT-900.md)'s Appendix B builds a state from two
associations under orthonormal keys k₁ and k₂ and writes a new value under
k₃ = k₂. The gated rule of Peng et al. (2021), W ← (1 − β)W + βv ⊗ k,
moves the value under k₂ toward the new one and also scales the value
under k₁ by (1 − β), "in the worst case" erasing it. The delta rule moves
the value under k₂ by the same amount and leaves k₁'s untouched. The paper
concludes that its rule "differs from Peng et al. (2021)'s one on this
property of updating associations while keeping other 'unrelated' ones
intact". The feature map is omitted and the keys are assumed orthogonal.
No experiment compares the two rules.

## Why it is superseded

**The comparison it did not run was later run, and the gate won.**
[LIT-137](../literature.d/LIT-137.md) trained DeltaNet and Gated DeltaNet, which adds a data-dependent
decay α to the delta update, S ← α S (I − β k kᵀ) + β v kᵀ, at 1.3B
parameters on 100B tokens under one recipe. The gated rule had lower
WikiText perplexity (16.42 against 17.71) and LAMBADA perplexity (12.17
against 16.88), a higher average over eight commonsense tasks (55.32
against 52.14; Table 3), and a higher average on six retrieval-heavy tasks
(30.6 against 26.2). The comparison is not the one Appendix B argued
about: the gate in [SOTA-135](SOTA-135.md) is added *to* the delta rule rather than
replacing it, so the targeted edit is kept and the decay is the addition.
What it settles is that a global forgetting term was worth having on top.

**What the argument still gets right.** [LIT-137](../literature.d/LIT-137.md)'s single-needle tests
(Table 2) show the cost Appendix B describes, and [LIT-137](../literature.d/LIT-137.md) names it
itself: "Decay hurts memory retention" (§3.2). On the pass-key task, with
repeated synthetic filler, the
ungated DeltaNet scored 96.8, 99.0 and 98.8 at 2K, 4K and 8K tokens,
against 88.4, 91.4 and 91.8 for the gated rule, which lets a single stored
key decay. On the two tasks set in real essays the gated rule was far
ahead (at 4K, 92.2 against 18.6 and 27.6 against 22.4), which [LIT-137](../literature.d/LIT-137.md)
reads as the ungated rule failing to clear memory. So the trade is real,
and at this scale the general tasks favour the gate.

**The orthogonality assumption carries the argument.** With keys that
overlap, the delta rule's correction along k also changes every value
stored under a key with a component along k. [SOTA-135](SOTA-135.md) states that limit
for the sentence it took from this appendix.

## Conditions

One argument, and against it one comparison at one scale from the group
that built the gated rule, single runs. The ungated rule is not shown to be
worse at every task: for retaining a few exact keys over long spans with
no clutter, the pass-key numbers above favour it.

## Source

Schlag, Irie and Schmidhuber (2021), [LIT-900](../literature.d/LIT-900.md) — Appendix B.

## Known implementations

-
