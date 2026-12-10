---
status: Deferred
promote_when: >-
  A reading of Front-Loading Reasoning (LIT-tmpezmjw) that finds its
  stage-controlled comparisons hold at a stated scale, or another group's
  comparison above 1B parameters of the same pipeline with and without long
  reasoning traces in pretraining and midtraining, with the post-training
  held fixed, the trace tokens either matched or charged to the arm that
  has them, and more than one run per arm. What would not count: another
  model that puts reasoning data in every phase and scores well, as
  ZAYA1-8B does, or a comparison at 90M, which SOTA-123 already holds and
  its own source says should not carry to large models.
consensus: unreplicated
consensus_note: >-
  In the record, one study claims the stage comparison (LIT-tmpezmjw, NVIDIA,
  unread) and one lab from another group adopts it (LIT-867, Zyphra). The
  tiny-model result behind SOTA-123 (LIT-119) points the same way at 90M.
  Nobody in the record disagrees, and how far the wider field mixes long
  reasoning traces into pretraining has not been looked at here.
title: 'Mix long chain-of-thought traces into every pretraining phase, rising to most of the midtraining mix'
version: 1
tags:
- data-pipeline
- adaptation-and-tuning
- training-optimization
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B, §I, §III-A, Table III) is statement and adoption: long
# chain-of-thought data in every pretraining and midtraining phase, 86.1% of
# the 32K midtraining mix. It trains no arm without the traces.
- LIT-867
introduced_by:
# Front-Loading Reasoning (Akter et al., 2025), which ZAYA1-8B cites as its
# motivation. Registered from its abstract and not read.
- LIT-tmpezmjw
implementations:
- ZAYA1-8B
summary: >-
  Akter et al. (2025), [LIT-tmpezmjw](../literature.d/LIT-tmpezmjw.md), adopted by ZAYA1-8B ([LIT-867](../literature.d/LIT-867.md)). Do not
  hold reasoning traces back for SFT: mix long chain-of-thought data into
  pretraining from the start, and raise its share through the later phases
  until it is most of midtraining. ZAYA1-8B makes it 86.1% of a 1.2T-token
  32K midtraining mix and 75.0% of its SFT. Front-Loading Reasoning's
  abstract claims a 19% average gain that later SFT does not recover.
  Deferred: that study is registered from its abstract, and ZAYA1-8B has no
  arm without the traces.
---
<!-- inactive-ok-file: LIT-tmpezmjw, SOTA-tmp0m3cv, SOTA-tmpvkt8r — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpga53t: Mix long chain-of-thought traces into every pretraining phase, rising to most of the midtraining mix

## What to do

Filed at the record's owner's decision as a recipe in use, not as a finding
([DP-006](../../docs/design-principles.md#dp-6)). As ZAYA1-8B runs it ([LIT-867](../literature.d/LIT-867.md), §III, Tables II and III):

- Include long chain-of-thought traces in the pretraining mix, alongside web,
  code, math and multilingual data, and raise their share with the code,
  math and instruction-formatted data in the second phase (ZAYA1-8B: 8T then
  4T tokens at 4K context).
- Make them the majority of midtraining. ZAYA1-8B's 32K midtraining, 1.2T
  tokens, is 86.1% long-CoT traces, 5.7% web and multilingual, 3.0% code,
  3.0% math and STEM, 0.8% natively long documents and 1.4% short
  instruction data.
- Keep them in SFT (75.0% of ZAYA1-8B's 660B-token, 131K-context SFT).

Traces longer than the context have to be cut to fit; ZAYA1-8B trims the tail
of the reasoning and keeps the answer, re-trimming at each context length
([SOTA-tmp0m3cv](SOTA-tmp0m3cv.md)).

## Why

ZAYA1-8B says it does this because "including reasoning data during
pretraining can produce gains that post-training alone does not recover",
citing Front-Loading Reasoning ([LIT-867](../literature.d/LIT-867.md), §I and §III-A). That paper's
abstract claims the first systematic study of reasoning data introduced at
different stages, with a 19% average gain from adding it in pretraining
that later SFT did not fully recover even with more data, an asymmetry in
which pretraining benefits most from diverse reasoning data and SFT from
high-quality data, and a warning that scaling SFT data naively can wash out
the early gain ([LIT-tmpezmjw](../literature.d/LIT-tmpezmjw.md), abstract). Its scale, baselines and number of
runs are unknown here until it is read.

The record's measured evidence for putting reasoning data before the
post-training stage is at 90M: pretraining from scratch on reasoning traces
beat pretraining followed by reasoning SFT (AIME25 pass@16 9/30 against
2/30), the result [SOTA-123](SOTA-123.md) is filed on ([LIT-119](../literature.d/LIT-119.md)). Its source says it should
not hold at 100B, where the reasoning corpus is small beside the model's
memorization window. ZAYA1-8B, at 0.76B active and 8.4B total, sits between
and tests neither.

This varies [SOTA-129](SOTA-129.md)'s three-stage recipe at its first stage: pretraining is
no longer on general data alone. It is a stronger form of [SOTA-tmpvkt8r](SOTA-tmpvkt8r.md),
which raises the share of high-quality data only in the final decay; here a
single kind of data becomes most of the late mix.

## Conditions

**ZAYA1-8B has no control.** No arm trains without the traces, or with them
only in SFT, so its benchmark results (AIME'26 68.3 at the SFT checkpoint,
89.1 after RL; [LIT-867](../literature.d/LIT-867.md), Table IX, one run) say nothing about the placement.
The report states it did not identify a truncation-specific failure mode,
which is about trimming, not about mixing.

**"Every phase" is the authors' description.** §III-A says every pretraining
and midtraining phase included long-CoT data, while Table II lists the first
4K phase's emphasis as broad web, code, math and multilingual and adds
reasoning only in the second. The share of traces in the first two phases is
not given; Table III covers midtraining and SFT only.

**What the traces displace is not counted.** At 86.1% of a 1.2T-token phase,
about a trillion tokens of reasoning traces replace other data. ZAYA1-8B
trails Nemotron 3 Nano and OLMo-3.1-32B-Think on IFEval (85.6 against 92.8
for the former) and the latter on MMLU-Pro ([LIT-867](../literature.d/LIT-867.md), Table VIII), which may
or may not be related; nothing separates it.

**Teacher traces are synthetic.** The traces come from strong teacher models
and often exceed 10K tokens ([LIT-867](../literature.d/LIT-867.md), §III-A). The recipe presupposes access
to such a teacher and enough trace tokens to make up most of a trillion-token
phase.

**Scale.** One adopter, at under 1B active parameters. The argument against
it at large scale ([LIT-119](../literature.d/LIT-119.md)'s memorization-window arithmetic, [SOTA-129](SOTA-129.md)'s
conditions) is untested in either direction.

## Source

Zyphra (2026), [LIT-867](../literature.d/LIT-867.md) — ZAYA1-8B, §I, §III-A, Tables II and III,
statement and adoption. Read in full: [NOTE-438](../notes.d/NOTE-438.md).
Akter et al. (2025), [LIT-tmpezmjw](../literature.d/LIT-tmpezmjw.md) — Front-Loading Reasoning, the origin;
registered from its abstract.

## Known implementations

- ZAYA1-8B
