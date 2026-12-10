---
status: Deferred
promote_when: >-
  A language model trained at matched parameters, data and tokens with a
  per-layer ramp of head count and FFN width against the uniform transformer
  the ramp reduces to (α_min = α_max = 1, constant β), with more than one run
  per arm and the step time of both reported. A reading of DeLighT
  (LIT-tmpzeaii) that finds block-wise scaling ablated apart from the
  DeLighT transformation would be a start. What would not count: another
  model that ships the ramp and beats other models trained on other data, as
  OpenELM does, or a comparison that changes depth, tokens or checkpoint
  treatment along with the allocation.
consensus: unreplicated
consensus_note: >-
  One group. The ramp was proposed in DeLighT (LIT-tmpzeaii) and adopted in
  OpenELM (LIT-865), both with Mehta as first author, so the adoption is not
  independent of the proposal. Nothing in the record has disagreed with the
  ramp itself; the record's work on reshaping at fixed size (LIT-028,
  LIT-681, SOTA-419) finds that reshaping buys little, which bounds the
  expected gain without testing this shape.
title: 'Vary head count and FFN width linearly with depth, narrow near the input and wide near the output'
version: 1
tags:
- model-architecture
- tiny-models
date: '2026-12-10'
source:
# LIT-865 (OpenELM) is statement and adoption: it ships the ramp at four
# sizes and never trains the uniform control it defines (§2.1). It is not
# evidence that the ramp helps (NOTE-429, C1: unsupported).
- LIT-865
introduced_by:
# DeLighT (2020), by the same first author, is where OpenELM says the
# scheme comes from ("also referred as block-wise scaling"). Registered from
# its abstract and not read.
- LIT-tmpzeaii
implementations:
- OpenELM
summary: >-
  Mehta et al. (2020, 2024), [LIT-tmpzeaii](../literature.d/LIT-tmpzeaii.md) and [LIT-865](../literature.d/LIT-865.md). Give each layer its
  own head count and FFN multiplier, ramped linearly from a minimum at the
  first layer to a maximum at the last; OpenELM uses heads from 0.5 to 1.0 of
  d_model/d_h and FFN multipliers from 0.5 to 4.0 at every size. Deferred:
  OpenELM defines the uniform transformer as the ramp's special case and
  never trains it, and its comparison with OLMo changes data, tokens, depth,
  tokenizer and checkpoint treatment at once. Filed so the design has a
  record, not because it has been shown to help.
---
<!-- inactive-ok-file: LIT-tmpzeaii, SOTA-419 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp4cuf6: Vary head count and FFN width linearly with depth, narrow near the input and wide near the output

## What to do

This is a design that ships, not a finding. Filing it is not endorsement
([DP-006](../../docs/design-principles.md#dp-6)). As stated by its users:

For layer i of N, set the number of attention heads to α_i · d_model / d_h
and the FFN width to β_i · d_model, with α_i and β_i linear in i from
(α_min, β_min) at the first layer to (α_max, β_max) at the last. OpenELM
([LIT-865](../literature.d/LIT-865.md), §2.1, Eq. 1, Table 9) uses α from 0.5 to 1.0 and β from 0.5 to 4.0
at all four sizes; at 1.1B (28 layers, d_model 2,048, d_h 64) that is 16
heads rising to 32 and an FFN of 1,024 rising to 8,192. How a fractional
head count is rounded is not stated.

## Why

The only reason given is one sentence of OpenELM: isotropic models "may not
allocate parameters efficiently" ([LIT-865](../literature.d/LIT-865.md), §1), and the non-uniform allocation
"lets OpenELM to better utilize the available parameter budget for achieving
higher accuracies" (§2.1). OpenELM shows that a model built this way trains
and ships at 270M to 3B. It does not show that the ramp is why it scores as
it does: the reading ([NOTE-429](../notes.d/NOTE-429.md)) grades the claim that layer-wise scaling
raises accuracy as unsupported, and recommends against citing the paper as
evidence for it.

The design is DeLighT's block-wise scaling ([LIT-tmpzeaii](../literature.d/LIT-tmpzeaii.md)), which ramps block
depth and width from shallow and narrow near the input to deep and wide near
the output, alongside a reworked block (the DeLighT transformation). Its
abstract reports parity with baseline transformers at two to three times
fewer parameters, for the whole architecture. Nobody here has read it, so
whether it separates the cross-block ramp from the within-block change is
unknown.

## Conditions

**There is no control.** OpenELM defines α_min = α_max = 1 with constant β as
the uniform transformer and never trains it, at any size. The α and β ranges
are given without a search ([LIT-865](../literature.d/LIT-865.md), §2.1, Table 9; [NOTE-429](../notes.d/NOTE-429.md)).

**The comparison that stands in for one changes everything else.**
OpenELM-1.08B beats OLMo-1.18B by 2.36 points on a five-task average (45.93
against 43.57, [LIT-865](../literature.d/LIT-865.md) Table 4b), with 4.04 of those points from TruthfulQA
and MMLU at chance for both. OpenELM trained on about 1.5T tokens of a
different public mixture against OLMo's 3.0T, with the LLaMA tokenizer, 28
layers against 16, and was scored as the average of its last five
checkpoints while OLMo was scored as released. Every arm is one run.

**The record's work on shape at fixed size bounds what to expect.** Kaplan
et al. ([LIT-028](../literature.d/LIT-028.md)) found width, depth and heads to have minimal effects on
upstream loss within a wide range, and Cramming ([LIT-681](../literature.d/LIT-681.md)) found funnel,
deep-narrow, wide and FFN-every-k shapes all within about 0.1 MLM loss at a
one-GPU budget. Neither tested a per-layer ramp. [SOTA-419](SOTA-419.md) draws the
practical conclusion: at a fixed budget, reshaping at constant size buys
little, and the changes worth making cut step time.

**It may cost speed.** OpenELM-1.08B generates at 92.15 tokens/s against
OLMo-1.18B's 203.40 on one RTX 4090 ([LIT-865](../literature.d/LIT-865.md), Table 7a). The authors blame a
naive RMSNorm called 113 times per token; Apex's RMSNorm lifts it only to
113.42, so most of the gap remains, and depth and the uneven layer shapes are
not separated. Measure step time and decode speed before adopting it.

**The direction is unargued.** Nothing in the record says why thin early
layers and wide late ones. [THEORY-020](../theory.d/THEORY-020.md), the record's nearest account of why
layers might deserve different budgets, finds the middle layers the most
deletable, which would point at thinning the middle rather than a monotone
ramp.

## Source

Mehta et al. (2024), [LIT-865](../literature.d/LIT-865.md) — OpenELM, statement and adoption. Read in full:
[NOTE-429](../notes.d/NOTE-429.md).
Mehta et al. (2020), [LIT-tmpzeaii](../literature.d/LIT-tmpzeaii.md) — DeLighT, the origin; registered from its
abstract.

## Known implementations

- OpenELM (Apple, CoreNet)
