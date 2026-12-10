---
status: Deferred
promote_when: >-
  An ablation of the shared frozen embedding and output head against a
  drafter of the same total size, data and conditioning that trains its
  own (or a trainable copy of the target's), reporting acceptance,
  wall-clock speedup and training cost, with more than one run per arm.
  What would not satisfy it: another drafter that shares them and reports a
  good speedup, which is what the record already holds; or the parameter
  count, which is arithmetic.
consensus: emerging
consensus_note: >-
  Adopted by at least two independent groups, EAGLE's (LIT-tmpxdztf, and
  EAGLE-3, LIT-185) and DFlash's (LIT-tmpeien5), and tested by neither.
  Adoption, not evidence (DP-005). Medusa (LIT-tmpjf0g5) does the opposite:
  each head carries a trainable copy of the LM head, initialised from it.
  A DP-007 case: the step every feature-reading drafter in the record takes,
  with no measurement of the alternative.
title: "Give a trained drafter the target's frozen embedding and output head, and train only its own layers"
version: 1
tags:
- inference-optimization
- model-architecture
- adaptation-and-tuning
date: '2026-12-10'
source:
# Neither paper ablates the choice. LIT-tmpxdztf (EAGLE) introduces it and
# gives the trainable-parameter counts it produces (§3.1, §4).
# LIT-tmpeien5 (DFlash) adopts it for a block-diffusion drafter and states
# the reason (§4.1). Both are cited for what they did, not as tests.
- LIT-tmpxdztf
- LIT-tmpeien5
introduced_by:
- LIT-tmpxdztf
implementations:
- SafeAILab/EAGLE
summary: >-
  Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE; Chen et al. (2026), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) —
  DFlash. Reuse the target's token embedding and LM head in the drafter,
  frozen, and train only the drafter's own layers: 0.24–0.99B trainable
  parameters for 7B–70B targets in EAGLE. Every feature-reading drafter in
  the record does this and none tests it, so it is filed as probably right
  and not yet shown.
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmpb295u, SOTA-tmphbx8d — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# SOTA-tmpkjk9x: Give a trained drafter the target's frozen embedding and output head, and train only its own layers

## What to do

When you train a drafter for [SOTA-227](SOTA-227.md) that reads the target's hidden
states:

1. Embed the drafter's input tokens with the target's embedding table.
2. Produce the drafter's token distribution with the target's LM head.
3. Keep both frozen and shared with the target at serving time, so the
   drafter holds no vocabulary-sized matrix of its own. Train only its own
   layers (one decoder layer in EAGLE, five in DFlash) and any projection
   of the target's features.

## Why it is done

**It makes the drafter small.** EAGLE ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), §4) counts 0.24B,
0.37B, 0.56B and 0.99B trainable parameters for 7B, 13B, 33B and 70B
targets, about 1.4–3.4% of the target, and 0.28B for Mixtral 8x7B. Medusa
([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)), which gives each of five heads a trainable copy of the LM
head, comes to about 740M at 7B by the record's arithmetic, roughly three
times EAGLE's head. Sharing also means no second copy of the
vocabulary-sized matrices is held in memory when serving, which grows with
the vocabulary.

**It keeps the drafter in the target's representation space.** DFlash
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), §4.1) shares and freezes both "to improve training
efficiency", saying it "reduces the number of trainable parameters and
encourages the draft model to function as a lightweight diffusion adapter
tightly aligned with the target model's representation space". That is
the reason given; it is not measured.

## Conditions

**Never tested.** No paper in the record compares a drafter that shares the
frozen embedding and head with one that trains its own at matched size and
data. The size saving is arithmetic. Whether a trainable output head would
buy acceptance, as Medusa's trained copies might for heads that predict
several tokens ahead, is open. That is why this is `Deferred`: everyone
whose drafter reads the target's features does it, and nobody has looked.

**It needs a shared vocabulary and access to the target's weights.** The
drafter and target must share a tokenizer (as [SOTA-227](SOTA-227.md) already requires),
and the drafter is tied to one target's embedding and head. A drafter
served beside a target behind an API cannot do this. Sharing the head
saves parameters, not compute: the drafter still projects onto the whole
vocabulary at the target's width every step, which is the cost that
[SOTA-tmphbx8d](SOTA-tmphbx8d.md)'s clustered output head cuts, untried on a shared head.

**Its pairing changed under it.** In EAGLE the frozen head read tokens off
a predicted feature, which the feature-regression objective kept in the
head's input space ([SOTA-tmpb295u](SOTA-tmpb295u.md)). EAGLE-3 ([LIT-185](../literature.d/LIT-185.md), [SOTA-229](SOTA-229.md)) dropped
that objective and kept the frozen head, so the head now reads whatever
the drafter's last layer learns to give it. Nobody reports whether that
changes the case for freezing it.

## Source

Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE, §3.1 and §4. Chen et al. (2026),
[LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) — DFlash, §4.1. The readings are [NOTE-tmpbte08](../notes.d/NOTE-tmpbte08.md) and
[NOTE-tmpr07ie](../notes.d/NOTE-tmpr07ie.md).

## Known implementations

- SafeAILab/EAGLE (EAGLE, EAGLE-2, EAGLE-3) and DFlash's drafters, by
  their papers' own description.
