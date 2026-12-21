---
number: 483
status: Deferred
formerly:
- SOTA-tmp0m3cv
promote_when: >-
  A training run at a context shorter than its reasoning traces that
  compares answer-preserving trimming with the two alternatives it
  replaces, dropping over-length samples and truncating from the end, on
  the same data and token budget, and reports reasoning-benchmark accuracy
  after training and after the stage that follows, with more than one seed
  or a margin well outside run-to-run noise. A comparison with cutting
  from the middle of the reasoning instead of its tail would settle the
  second half of the claim. What would not satisfy it: another recipe that
  trims this way and reports that nothing went wrong.
consensus: unassessed
consensus_note: >-
  One report uses it (LIT-867) and has no arm without it. The authors
  name no other group that trims training data this way; the closest
  methods they cite act on rollouts at inference or in RL, not on
  training data. Not assessed beyond that.
title: 'When a reasoning trace is longer than the training context, cut the tail of the reasoning and keep the answer, rather than dropping the sample or truncating the end'
version: 1
tags:
- data-pipeline
- training-optimization
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B), §III-A: the procedure, the argument for trimming the
# tail rather than the middle, and the report that no truncation-specific
# failure was seen. No arm without it.
- LIT-867
introduced_by:
- LIT-867
implementations: []
summary: >-
  Long-CoT traces from strong teachers often run past 10K tokens, with a
  tail past 30K, and a 4K or 32K pretraining context cannot hold them. ZAYA1-8B
  ([LIT-867](../literature.d/LIT-867.md)) keeps such a sample by cutting the end of its last reasoning
  block, just before the answer, then dropping earlier turns' reasoning,
  and discards the sample only when the answers alone do not fit; it re-trims
  at each context length. The paper reports no comparison with dropping or
  end-truncation, only that it "did not observe obvious artifacts".
---
<!-- pattern-ok-file: retired-citations SOTA-152, SOTA-547 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-483: When a reasoning trace is longer than the training context, cut the tail of the reasoning and keep the answer, rather than dropping the sample or truncating the end

## What to do

When a sample with `<think>…</think>` reasoning followed by an answer does
not fit the training context C, [LIT-867](../literature.d/LIT-867.md) (§III-A) applies, in order:

1. **Keep it unchanged** if the whole conversation fits.
2. **Trim the tail of the last reasoning block**, immediately before the
   answer, keeping the start of the reasoning and the whole answer, to
   exactly the length that fits.
3. **Drop earlier turns' reasoning blocks** in a multi-turn sample, keeping
   their answers, and repeat step 2.
4. **Drop the sample** only if the answer sections alone exceed C.

Do it offline, and **re-trim the source data at every context length you
train at** (4K, 32K and 131K in ZAYA1-8B), so each stage keeps as much of
each trace as fits and later stages see near-complete traces.

## Why

At a 4K context a teacher's trace can be handled three ways (§III-A).
Dropping it loses the reasoning signal entirely. Truncating from the end
keeps the reasoning's opening and loses the answer, which trains the model
on reasoning that never reaches a conclusion. Trimming keeps both ends.

The argument for cutting the **tail** of the reasoning rather than its
middle is the paper's, and it is unmeasured: the opening of a trace holds
the problem decomposition, planning and exploration, while the tail is
more local, consolidating the chosen approach into the answer, so cutting
it keeps more of the planning signal and leaves a prefix, a cut and an
answer that stay causally aligned. The authors concede that the jump from
truncated reasoning to answer is "distributionally artificial". Their only
evidence on the result is that pass-rate evaluations after pretraining and
midtraining "remained strong" and that they "did not identify a
truncation-specific failure mode" downstream.

This addresses the case best-fit packing ([SOTA-152](SOTA-152.md)) cannot: a single
sample longer than the window. [LIT-203](../literature.d/LIT-203.md), [SOTA-152](SOTA-152.md)'s source, showed that
training on fragments whose context was cut away costs accuracy and adds
hallucination; that result is about splitting documents across sequence
boundaries, not about this trim, and does not test it.

## Conditions

- **No comparison.** No arm drops the over-length samples or truncates from
  the end, and none cuts the middle instead of the tail. The status is
  `Deferred` because the procedure is plausible and unmeasured.
- **It matters most where the context is shortest.** ZAYA1-8B trimmed
  hardest at 4K, where long-CoT data was mixed into pretraining, and says
  most reasoning datasets fit whole at 131K. A recipe that sees reasoning
  traces only at long context has little to trim.
- **The model is trained on answers that follow reasoning that stops
  short.** Whether that teaches the model to jump to answers at inference
  is exactly what the missing comparison would show.
- **Single run**, one model (ZAYA1-8B, 0.76B active).

The trimming exists because ZAYA1-8B puts long traces into 4K and 32K phases at all; that placement is filed separately as [SOTA-547](SOTA-547.md), `Deferred`.

## Source

Washbourne et al. (2026), [LIT-867](../literature.d/LIT-867.md) — ZAYA1-8B, §III-A.

## Known implementations

- ZAYA1-8B's data pipeline ([LIT-867](../literature.d/LIT-867.md)).
