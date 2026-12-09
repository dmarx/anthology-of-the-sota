---
status: Proposed
promote_when: >-
  The same measurement with what it is for: a sliding-window model served
  at its trained window and at narrower ones, with measured latency or
  memory alongside quality, quality including long-context retrieval at
  the deployed length, on more than one model. One perplexity number per
  window does not settle it.
title: 'Serve an interleaved sliding-window model with a narrower window than it was trained with, if you need the memory'
version: 1
tags:
- inference-optimization
- attention-techniques
date: '2026-12-09'
source:
- LIT-tmpycr7b
introduced_by:
- LIT-tmpycr7b
extends:
- SOTA-tmpocplo
consensus: unreplicated
consensus_note: >-
  One measurement on one model (LIT-tmpycr7b, Table 10), with no timing
  and no task score. No model in the record is reported as served this
  way.
summary: >-
  Gemma Team (2024), [LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md). Gemma 2's 9B, trained with 4,096-token
  local windows alternating with global layers, scored validation
  perplexity 1.63, 1.63 and 1.64 when its local window was cut to 4,096,
  2,048 and 1,024 at inference. The paper calls this "a leverage for
  slight inference speed gain" and measures no speed. Single model,
  single run, evaluation length and data not stated.
---

<!-- inactive-ok-file: SOTA-tmpocplo — Proposed, the layout this practice extends, filed in the same contribution -->

# SOTA-tmphnsqo: Serve an interleaved sliding-window model with a narrower window than it was trained with, if you need the memory

## Source

Gemma Team (2024), [LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md) — Gemma 2, §5 and Table 10. Read as
[NOTE-tmpuhhb6](../notes.d/NOTE-tmpuhhb6.md).

## The practice

In a model that interleaves sliding-window and global layers
([SOTA-tmpocplo](SOTA-tmpocplo.md)), the window of the local layers is a dial that can be
turned after training. Each local layer's cache holds at most the window,
so halving the window halves those layers' cache and attention cost.
Gemma 2 reports that its 9B barely notices: the global layers still see
everything, and the local layers lose only their far edge.

## What was measured

One model, Gemma 2 9B, trained with a 4,096-token window. Validation
perplexity at inference windows of 4,096, 2,048 and 1,024: 1.63, 1.63,
1.64 ([LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md), Table 10). The evaluation length and data set are not
given, and 1.63 is implausibly low for a 9B on general text, so the unit
is unclear. No speed or memory is measured, and no task is scored.

That fits Gemma 3's training-time window sweep ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md), Fig. 4),
where windows from 512 to 4,096 moved validation perplexity by about
0.02 at 2B. That is a different experiment: each window was trained,
not narrowed afterwards.

## Conditions

- **Only where global layers carry the long range.** In a model with
  sliding windows in every layer, narrowing the window narrows what the
  whole model can see
- **The saving is in the local layers only.** At Gemma 2's 1:1 ratio and
  8K context, the local layers hold a third of the cache, so halving
  their window saves about a sixth of it. At 5:1 the share is larger
- **Perplexity is the wrong test for what is lost.** The local layers'
  far edge is where mid-range dependencies live. Retrieval and
  long-context tasks are untested, and [LIT-801](../literature.d/LIT-801.md) found short-context
  signals poor predictors of long-context quality

## What this does not say

**It does not say the gain is worth having.** No speed or memory saving
was measured.

**It does not say how far the window can go.** The narrowest point
tested is a quarter of the trained window.

## Known implementations

- None reported. Gemma 2 suggests it and does not say any deployment
  uses it
