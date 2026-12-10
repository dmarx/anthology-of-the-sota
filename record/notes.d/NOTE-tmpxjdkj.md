---
status: Skimmed
paper: LIT-tmpji3pi
title: 'GliDe with a CaPE: A Low-Hassle Method to Accelerate Speculative Decoding'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for one question. GliDe's drafter adds a cross-attention sub-layer that reads the frozen target's KV cache, but keeps its own self-attention over the sequence, so it reads the target's cache in addition to its own and does not remove the drafter's prefill.
---
<!-- inactive-ok-file: LIT-tmpji3pi, LIT-tmpudcfc, SOTA-tmp7dqrx, SOTA-tmpbhwv4 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpxjdkj: GliDe with a CaPE: A Low-Hassle Method to Accelerate Speculative Decoding

*What was read: the abstract, the introduction (§1), §3's description of
the GliDe architecture and of the delayed-KV-cache training, and Figure 2's
diagram and caption as extracted text (not rendered). Not read: the
experiments, the results tables, CaPE's method beyond its first paragraph,
the related work and the appendices. Read on 2026-12-10 to check whether
the paper states the instruction of [SOTA-tmp7dqrx](../practices.d/SOTA-tmp7dqrx.md).*

## Contribution

From the sections read: a draft model for speculative decoding that reuses
the target's cached keys and values through an added cross-attention
sub-layer (GliDe), and a confidence-driven expansion of a single draft with
extra candidates (CaPE). The results were not read.

## Key insight

The target has already computed keys and values for every token it
verified, so a drafter can attend to them for free; the paper's bet is that
doing so makes the drafter's proposals agree more with the target.

## Key results

Not read. The abstract's figures (up to 2.17× walltime on Vicuna with
GliDe, 2.61× with CaPE) are on [LIT-tmpji3pi](../literature.d/LIT-tmpji3pi.md) and were not checked against a
table.

## Claims

Not filled: this is a skim.

## Method

- Each draft layer keeps the standard self-attention sub-layer and
  feed-forward sub-layer, and gets a cross-attention sub-layer between
  them (§3). The drafter's own self-attention runs over the sequence:
  Figure 2 shows the drafter's "history" with its own KV cache.
- The cross-attention's queries are the drafter's outputs for the current
  draft positions, projected once per target head to the target's key
  dimension. Its keys and values are the target's cache for the prefix up
  to the last verified token.
- Draft layer m reads target layer l = N_T − N_D + m, so the drafter's
  layers map to the target's top layers, which the authors presume are the
  most contextualized.
- The target is frozen throughout. Because at inference the target's cache
  lags the draft by up to the draft length ("KV cache delay"), training
  simulates the delay with a block-wise attention mask on the
  cross-attention sub-layers only.
- The drafters start from small LLaMA structures (LLaMA-68M and similar).
- CaPE borrows the token-tree verifier of SpecInfer ([LIT-tmpudcfc](../literature.d/LIT-tmpudcfc.md)) to
  verify the expanded candidates; its selection rule was not read.

## Bearing on the record

- [SOTA-tmp7dqrx](../practices.d/SOTA-tmp7dqrx.md) (cross-attend to the target's KV cache instead of
  prefilling a cache of its own) named GliDe as the earliest statement.
  It is not: GliDe keeps the drafter's own self-attention cache, so it
  states an older, narrower form (read the target's cache as well), and
  the practice's origin was left empty. Its walltime numbers, if read,
  would bear on the conditioning half of that practice, not on the
  removed prefill.
- [SOTA-tmpbhwv4](../practices.d/SOTA-tmpbhwv4.md) names GliDe with CaPE among partly dynamic draft trees
  before EAGLE-2. CaPE expands one draft with extra candidates; that is
  consistent, but its rule was not read.

## Limitations

Not assessed; the experiments were not read.

## Open questions

- Does the paper ablate the cross-attention, with the drafter's size and
  data held fixed? A line in the text mentions a controlled experiment on
  the KV cache; it was not read, and it is the result [SOTA-tmp7dqrx](../practices.d/SOTA-tmp7dqrx.md)'s
  `promote_when` comes closest to.
- What does the cross-attention cost per drafted token, against the
  drafter's own prefill?
- Is CaPE's verification exact under sampling?
