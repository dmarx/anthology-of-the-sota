---
status: Proposed
promote_when: >-
  A second group comparing, on one task and one serving stack, four
  arms: the large model decoded plainly, the large model under exact
  speculative decoding, a distilled smaller model decoded plainly, and the
  distilled smaller model under speculative decoding with a distilled
  drafter, at the temperature the application uses, on a decoder-only
  model above 7B, with quality measured with repeated samples. What would
  not satisfy it: the combination reported only against the large model
  decoded plainly, which credits the drafter with the replacement's gain.
consensus: unreplicated
consensus_note: >-
  One group (Google, LIT-tmpjaeqc), task-specialised T5 encoder-decoders,
  two tasks, plots only. Serving a distilled smaller model is common
  practice in its own right; combining it with a distilled drafter is this
  paper's proposal and nobody else's measurement.
title: 'To trade quality for latency, serve a smaller model distilled from the target, speculate on it with a distilled drafter, and measure the quality lost at the temperature you serve'
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmpjaeqc (DistillSpec) runs the model-garden study: raw, distilled,
# speculative and distilled-plus-speculative serving across five T5 sizes
# on XSum and GSM8K, greedy (Figure 6) and sampled (Figures C.29, C.30).
- LIT-tmpjaeqc
introduced_by:
- LIT-tmpjaeqc
extends:
- SOTA-tmpifrk2
implementations: []
summary: >-
  Zhou et al. (2023), [LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md) — DistillSpec, §5.3. Given a family of
  model sizes, distil the largest into a smaller one to serve, and run
  speculative decoding on that with a drafter distilled for it. Against
  plain decoding of T5-XXL, greedy, relative latency fell from 17.3 to 2.7
  on XSum (Rouge-2 23.1 → 23.0) and from 15.0 to 1.4 on GSM8K (accuracy
  33.1 → 34.8). Most of that is the smaller model, and under sampling on
  GSM8K it cost about four points that exact speculative decoding of the
  large model did not. One group, single runs.
---
<!-- inactive-ok-file: SOTA-tmpifrk2 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpwh6bc: To trade quality for latency, serve a smaller model distilled from the target, speculate on it with a distilled drafter, and measure the quality lost at the temperature you serve

## What to do

When you have a family of model sizes, care more about latency than about
reproducing the largest model exactly, and can train:

1. Distil the largest model into a smaller one for your task, and make
   the smaller one the model you serve.
2. Distil a still smaller drafter onto the model you now serve
   ([SOTA-tmpifrk2](SOTA-tmpifrk2.md)), and decode with [SOTA-227](SOTA-227.md)'s rule against it.
3. Measure quality against the large model at the decoding temperature
   you will serve at, not only greedily, and compare against the two
   simpler options: the distilled model decoded plainly, and the large
   model under exact speculative decoding.

What you serve is the distilled model's distribution. Speculative decoding
is exact against it, not against the model you started from.

## Why

**The two steps attack latency independently.** Distillation moves the
quality-latency curve by making a smaller model nearly as good; speculative
decoding then cuts that model's latency without changing its outputs.
DistillSpec ([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md), §5.3) emulates a model garden with the five T5
sizes from 77M to 11B and compares raw, distilled, speculative and combined
serving. Greedy, against plain decoding of T5-XXL, the combination cut
relative latency from 17.3 to 2.7 on XSum with Rouge-2 23.1 → 23.0, and from
15.0 to 1.4 on GSM8K with accuracy 33.1 → 34.8 (Figure 6): the paper's
6.4× and 10.7×.

## Conditions

**Most of the gain is the replacement.** The combined arm serves a smaller
distilled target (T5-XL, read from the figure), not XXL. On XSum the plain
T5-XL point already sits near relative latency 4.6 at about 22 Rouge-2
(Figure 6, read from the plot), so the replacement buys roughly 3.8× of the
6.4× and the drafter the rest. The headline compares the combination only
with the large model decoded plainly.

**Under sampling it is lossy, and exact speculation may be the better
trade.** On GSM8K at temperature 1, plain XXL scores about 32.7 at
relative latency about 14.8, and exact speculative decoding of XXL keeps
that score at about 7.1, while the distilled-plus-speculative arm reaches
about 28.8 at about 1.6 (Figure C.30a, read from the plot). The paper
itself notes "a substantial gap between the distilled model and the larger
teacher model" under sampling and that speculative decoding then "remains a
valuable approach". On XSum at temperature 1 the raw XL model scores about
as well as XXL (Figure C.29a), so there the loss does not appear.

**Task-specialised, small, greedy-first.** T5 encoder-decoders fine-tuned
per task, a target of at most 11B, two tasks, batch 1, single runs, every
value of the study plotted rather than tabulated.

**It is not a speculative-decoding speedup.** The ratio against plain XXL
mixes a model change with a decoding change; quote the two separately.
[SOTA-tmpifrk2](SOTA-tmpifrk2.md)'s own wall-clock gains, 2–24% over an undistilled drafter on
the same target, are the drafter's share.

## Source

Zhou et al. (2023), [LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md) — DistillSpec, §5.3, Figure 6 and
Figures C.29–C.30. The reading is [NOTE-tmplwwrm](../notes.d/NOTE-tmplwwrm.md).

## Known implementations

-
