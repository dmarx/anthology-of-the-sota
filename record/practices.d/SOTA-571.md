---
number: 571
status: Proposed
formerly:
- SOTA-tmpl3dhv
promote_when: >-
  A second group pre-training an encoder for transfer with a large
  vocabulary, comparing the coupled baseline against an untied model with a
  narrow input table whose saving goes to depth, at matched pre-training
  compute rather than matched parameter count, with more than one
  pre-training seed per arm. What would not count: a larger model built
  this way (RemBERT is one) compared with a model that differs in data and
  everything else, or another comparison matched on fine-tuning parameters
  only, which is the comparison already in hand.
consensus: unreplicated
consensus_note: >-
  One group (LIT-870), one pre-training run per arm at 177M, with
  fine-tuning averaged over three runs. Cramming (LIT-681) found untied and
  factorized embeddings no help in a BERT trained for one GPU-day, in a
  single run with no reinvestment arm, which is consistent with the gain
  here being bought with compute. RemBERT ships the design; that is
  adoption by the same group (DP-005).
title: 'In an encoder pre-trained for transfer, untie the embeddings, narrow only the input table, and spend what it saves on depth if you can pay for the compute'
version: 1
tags:
- model-architecture
- representation-and-encoding
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-870 (Chung et al.) holds every measurement: Tables 3, 4 and 6 within
# the paper, Table 12 against its own coupled baseline.
- LIT-870
introduced_by:
# ALBERT (LIT-668) narrowed a coupled embedding to save parameters; narrowing
# only the input side of an untied pair, and reinvesting, is Chung et al.'s.
- LIT-870
implementations: []
summary: >-
  Chung et al. (2020), [LIT-870](../literature.d/LIT-870.md). In a 177M multilingual encoder with a 120k
  vocabulary, an untied 128-wide input table projected to the hidden width
  saves 77M of 177M fine-tuning parameters and costs 2.1 points of a
  six-task average (62.3 → 60.2). Spending the saving on 23 layers instead
  of 12 gives 66.2 at 178M fine-tuning parameters, +3.9 over the coupled
  baseline, but at about twice the per-token compute. Narrowing both
  sides instead of the input alone costs far more (56.6). Single
  pre-training runs.
---
<!-- pattern-ok-file: retired-citations SOTA-469 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-571: In an encoder pre-trained for transfer, untie the embeddings, narrow only the input table, and spend what it saves on depth if you can pay for the compute

## What to do

In a masked-language-model encoder that will be fine-tuned, whose output
embedding is used only in pre-training and thrown away:

1. Untie the input and output embeddings.
2. Make the input table narrow (128–256) and project it up to the hidden
   width. Keep the output side at least as wide as the hidden width.
3. Spend the parameters saved on more layers, if the extra per-token
   compute at fine-tuning and inference is acceptable. If it is not, the
   narrow input table alone is a parameter saving with a price (below).

Do not narrow both sides together, which is what ALBERT's factorized
embedding ([LIT-668](../literature.d/LIT-668.md)) does when it shares one 128-wide table for input and
output.

## Why

**Narrowing the input table is cheap for its size; narrowing both is
not.** [LIT-870](../literature.d/LIT-870.md) trains an mBERT-shaped encoder (12 layers, d = 768, 120k
vocabulary, 26B Wikipedia tokens) and reports the average of six XTREME
tasks, each fine-tuned three times. The coupled baseline scores 62.3 at
177M parameters. With an untied 128-wide input table and the output at
768, the model has 100M fine-tuning parameters and scores 60.2 (Table 6).
With both sides at 128 it scores 56.6 (Table 4). ALBERT's coupled
factorization at E = 128 takes XNLI from 70.7 to 68.1 on the same
multilingual baseline (Table 12), where narrowing only the input took it to
70.4 (Table 3). ALBERT itself reported a 0.8-point MNLI cost at a 30k
English vocabulary; the paper puts its larger multilingual cost down to the
vocabulary, which it never varies.

**Reinvested in depth, the saving more than pays for itself at equal
parameters.** Table 6 spends the 77M two ways. Widening the layers to
d = 1024 gives 64.5 at 168M fine-tuning parameters, and 23 layers at
d = 768 give 66.2 at 178M, against the coupled 177M baseline's 62.3. Every
task rises, XNLI 70.7 → 73.6 and TyDi-GoldP EM 40.7 → 48.2 for the deep
arm.

## Conditions

- **The comparison is matched on parameters, not compute.** 77M moved out
  of a lookup table, which costs no FLOPs, into eleven transformer layers,
  which do. The 23-layer encoder does about twice the per-token work of
  the 12-layer baseline at fine-tuning and inference, and the paper reports
  no FLOPs or throughput. Cramming ([LIT-681](../literature.d/LIT-681.md)), which holds compute fixed at
  one GPU-day, tried untied and factorized embeddings and found neither
  helped; it ran no reinvestment arm. If compute is the budget, nothing in
  the record shows this design ahead.
- **Without reinvestment it is a trade, not a free saving.** The paper's
  introduction says the input embedding "can be safely reduced"; on its own
  the cut costs 2.1 points (Table 6).
- **Encoders only.** A decoder-only model keeps its output embedding for
  every token it generates, so the output table is not discarded and the
  budget is different. For small decoders the record recommends the
  opposite, tying ([SOTA-469](SOTA-469.md)).
- **One scale, single pre-training runs, one vocabulary.** 177M at 120k
  (30k in an English appendix). RemBERT (Table 7) applies the design at
  575M fine-tuning parameters and beats XLM-R, but differs from it in data,
  languages, depth, width and tokens, so it does not test the technique.
- **Untying alone at equal width does little.** 62.3 → 62.7, mixed across
  tasks, at 92M more pre-training parameters (Table 2). The gain is in what
  untying permits, not in untying.

## Source

Chung, Févry, Tsai, Johnson and Ruder (2020), [LIT-870](../literature.d/LIT-870.md) — Tables 2, 3, 4, 6
and 12.

## Known implementations

- RemBERT ([LIT-870](../literature.d/LIT-870.md), §5): input width 256, output 1536, 32 layers
