---
status: Proposed
promote_when: >-
  A second group ablating the sampled-token input on a feature-reading
  drafter, with and without it at matched size and data, on more than one
  target, under sampling as well as greedy decoding, with more than one
  trained drafter per arm. What would not satisfy it: a comparison of a
  drafter that has the input against one that differs in other ways too
  (Medusa's heads against EAGLE), or later drafters that keep the input,
  which is adoption.
consensus: unreplicated
consensus_note: >-
  One ablation, on one target, from EAGLE's group (LIT-tmpxdztf). EAGLE-2
  (LIT-tmptzjb3) and EAGLE-3 (LIT-185) keep the input, which is the same
  group's adoption. EAGLE-2's same-device run of Medusa's released heads
  below EAGLE is consistent with it but confounded by architecture and
  training, and is also that group's.
title: "Give a draft head that reads the target's features the token actually sampled at the next position as well, not the feature alone"
version: 1
tags:
- inference-optimization
- model-architecture
date: '2026-12-10'
source:
# LIT-tmpxdztf (EAGLE) ablates the drafter's inputs on Vicuna 7B: token,
# feature, feature with the unshifted token, feature with the shifted
# token, at temperature 0 and 1 (Figures 4 and 8).
- LIT-tmpxdztf
introduced_by:
- LIT-tmpxdztf
extends:
- SOTA-227
implementations:
- SafeAILab/EAGLE
summary: >-
  Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE. A drafter that predicts from the
  target's last hidden state cannot tell which token was sampled from it,
  so give it that token's embedding beside the feature. On Vicuna 7B at
  temperature 0 that took the drafter from about 1.9× to 2.8×, and against
  the same inputs with the token not shifted, from about 2.1× to 2.75×,
  and to about 2.0× against 1.5× at temperature 1 (Figure 8, read from
  the plot). One target, single runs.
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmpdco7u, SOTA-tmpo8yhr — Proposed/Superseded; cited as related work, its status noted where it bears -->

# SOTA-tmpqcpjv: Give a draft head that reads the target's features the token actually sampled at the next position as well, not the feature alone

## What to do

When a drafter for [SOTA-227](SOTA-227.md) conditions on the target's hidden states, at
each drafting step give it, beside the feature at position i, the
embedding of the token that was sampled at position i + 1, the one the
feature produced. EAGLE ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)) concatenates the two, reduces them
to the hidden size with one linear layer, and runs a decoder layer on the
result. During drafting the token is the one the drafter itself just
sampled; during training it is the next token of the training sequence.

## Why

**A feature does not say which token was drawn from it.** Under sampling,
the same hidden state can be followed by different tokens, and each leads
to a different next feature. A drafter asked to predict the next feature,
or the token after next, from the hidden state alone has to hedge over
every branch. Medusa's heads ([SOTA-tmpdco7u](SOTA-tmpdco7u.md)) have the same problem in
predicting tokens two or more ahead. Giving the drafter the sampled token
removes the ambiguity ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), §1, Figure 3).

**Measured, it was the largest single gain.** EAGLE's input ablation on
Vicuna 7B on MT-bench ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), Figures 4 and 8) trains four drafters
of the same structure on the same data. At temperature 0 the text gives
1.5× for tokens only, 1.9× for the feature only and 2.8× for the feature
with the shifted token. The cleanest comparison is the fourth arm, the
feature with the token at the *same* position, which differs from EAGLE
only in the shift: about 2.1× against 2.75× at temperature 0 (τ about 2.8
against 3.7), and about 1.5× against 2.0× at temperature 1 (τ about 2.1
against 2.95), read from Figure 8 at the last epoch. The ordering holds at
every epoch plotted. The authors: shifting "adds no complexity yet markedly
enhances the draft model's capability".

## Conditions

**One target, one benchmark, single runs, read from a plot.** Only the
temperature-0 figures are stated in the text; the others are readings of
Figure 8 and approximate. No other paper ablates the input.

**The stated mechanism does not cover the greedy gain.** At temperature
0 the token is a function of the target's feature, so the sampling
ambiguity the paper describes does not arise at inference, yet the shift
helped about as much there. The paper's other observation, that discrete tokens
"mitigate feature error accumulation" (§4.3.2), is offered for the
unshifted arm. Why the shift helps under greedy decoding is not tested.

**Adoption is the same group's.** EAGLE-2 ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)) and EAGLE-3
([LIT-185](../literature.d/LIT-185.md), [SOTA-229](SOTA-229.md)) keep the token input, and EAGLE-2's same-device run of
Medusa's released heads, 1.76–2.07× against EAGLE's 2.78–2.95×, compares
designs that differ in more than this input.

**It applies to drafters that read the target's features step by step.** A
drafter that fills a block in one pass ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)) sees the last
verified token and nothing of the tokens it is drafting, and no paper here
tests the question for it.

## Source

Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE, §4.3.2, Figures 4 and 8. The
reading is [NOTE-tmpbte08](../notes.d/NOTE-tmpbte08.md).

## Known implementations

- SafeAILab/EAGLE, the authors' release; EAGLE-2 and EAGLE-3 keep the
  input.
