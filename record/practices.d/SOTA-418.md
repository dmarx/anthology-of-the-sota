---
number: 418
status: Proposed
formerly:
- SOTA-tmpjqtxk
consensus: unreplicated
consensus_note: >-
  One group, two FLOP budgets up to 1.3B-equivalent, one run per
  configuration. The record holds two other hierarchical byte-level
  comparisons against BPE. BLT (LIT-tmpqo6u9): single-stage entropy
  patching with hashed byte n-gram embeddings and Transformer local layers,
  level with or ahead of Llama 3's 128k BPE at 8B (61.1 against 60.0
  average, single runs). And LIT-879: a single-stage BLT without hash
  embeddings, which trails BPE by 0.039 bits per byte at 1e19 FLOPs and by
  0.002 at 2e21, single runs, and does not test the two-stage recipe. BPE remains the default everywhere the record looks (SOTA-007). Read
  as of 2026-09.
promote_when: >-
  A second group reproduces the matched comparison, with bytes per batch and
  FLOPs per byte both matched, two-stage learned chunking against a modern
  BPE tokenizer (not GPT-2's), at 3B-equivalent FLOPs or more, and reports
  wall-clock. More reports that byte models are robust to typos would not
  count, because every byte model is.
title: 'To drop the tokenizer without losing to BPE, use a two-stage hierarchy with learned chunk boundaries and SSM encoder and decoder layers, not an isotropic byte model'
version: 1
tags:
- representation-and-encoding
- model-architecture
date: '2026-09-25'
source:
- LIT-679
introduced_by:
- LIT-679
implementations:
- 'H-Net'
summary: >-
  Hwang, Wang and Gu (2025), [LIT-679](../literature.d/LIT-679.md). A byte-level model that must not
  lose to a BPE Transformer at matched data and FLOPs should be hierarchical.
  Isotropic byte stacks lose by about 9 downstream points. It should use
  Mamba-2 layers for the encoder and decoder around the main network, and it
  should learn its chunk boundaries across **two** stages. One learned stage
  only ties BPE and whitespace chunking. Expect about 2× slower training.
---
<!-- inactive-ok-file: SOTA-468, SOTA-tmp0xp88, SOTA-tmpiplu5, SOTA-tmpk01um — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-418: To drop the tokenizer without losing to BPE, use a two-stage hierarchy with learned chunk boundaries and SSM encoder and decoder layers, not an isotropic byte model

## Source

Hwang, Wang and Gu (2025), [LIT-679](../literature.d/LIT-679.md).

## What to do

If you want a tokenizer-free model:

1. **Do not use an isotropic byte-level stack.** At matched FLOPs, LlamaByte and
   MambaByte trail a BPE Transformer by about 9 points of downstream average.
2. **Go hierarchical.** Put a byte encoder and decoder around a main network
   that runs on chunks. Make the encoder and decoder SSM (Mamba-2) layers. The
   source finds this better than attention in a way that increases with the
   Mamba share, even on BPE inputs.
3. **Learn the boundaries, with smoothing,** and use **two stages**. One learned
   stage performs like whitespace chunking, which performs like BPE. The second
   stage is where the gain appears: 0.715 against 0.730 bits/byte at 1.3B
   FLOPs.

The recommendation originates with [LIT-679](../literature.d/LIT-679.md), which introduced H-Net and its
two-stage learned chunking. Its evidence is a chain of baselines that each
change one ingredient, all matched in bytes per batch and FLOPs per byte on a
100B-token FineWeb-Edu subset. At the XL (1.3B) budget a GPT-2 BPE Transformer
scores 0.730 bits/byte and 55.5 downstream average, whitespace chunking 0.726,
one learned stage 0.728, and two stages 0.715 and 58.2. At Large, the
isotropic LlamaByte scores 0.859 and 44.1 against the Transformer's 0.756 and
53.3, which is the 9-point gap behind the first instruction.

## Why

A fixed tokenizer commits to one segmentation before training, and it
compresses unevenly across languages and domains. Learned chunking lets the
model choose its units: whitespace-like at the first stage, multi-word units
at the second. The gain is largest where BPE's segmentation fits worst, which
is Chinese in the source.

## Conditions

- **Not the only route.** BLT ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md)) matches a 128k-vocabulary BPE
  model at 8B, FLOP-matched, with one stage of entropy-based patching,
  Transformer local layers and hashed byte n-gram embeddings. The
  two-stage instruction is H-Net's finding against its own one-stage arm,
  not against every one-stage design. BLT's own local-model recipe, hashed
  byte n-gram tables feeding a one-layer encoder with the depth in the
  decoder, is filed as [SOTA-tmpk01um](SOTA-tmpk01um.md), and its entropy patcher's inference
  fix as [SOTA-tmp0xp88](SOTA-tmp0xp88.md).
- **Up to 1.3B-equivalent FLOPs, one seed per configuration.** The source says
  it "remains to validate H-Net at larger model sizes".
- **About 2× slower training in wall-clock** at matched FLOPs, and more
  parameters at matched FLOPs.
- **The English baseline is GPT-2's tokenizer.** A modern BPE vocabulary might
  close some of the gap. On code the learned chunks only tie whitespace
  chunking.
- **Stability measures are part of the recipe**: norms at sub-network ends and
  per-stage learning-rate multipliers. Without the smoothing module the
  compression ratio "fluctuate[s] severely".
- **The bits-per-byte margin is not tokenizer-neutral.** A model uniform
  over bytes scores exactly 8 bits per byte. One uniform over an English BPE
  vocabulary fitted to FineWeb-Edu scores between 3.24 and 3.93, depending
  on the vocabulary size ([LIT-881](../literature.d/LIT-881.md), Table 2). GPT-2's tokenizer, H-Net's
  baseline, is not in that table, but a BPE arm starts some four bits
  ahead of a byte arm before either learns anything, and how much of that
  head start survives 100B tokens has not been measured ([SOTA-468](SOTA-468.md)). Put the
  weight on the downstream average, 58.2 against 55.5, which the head start
  does not touch

H-Net's second stage forming multi-word units is the record's strongest dissent from [SOTA-tmpiplu5](SOTA-tmpiplu5.md)'s default of keeping subword tokens inside word boundaries.

## Known implementations

- H-Net, the source's code and checkpoints.
