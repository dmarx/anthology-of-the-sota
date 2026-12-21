---
number: 510
status: Proposed
formerly:
- SOTA-tmp80srp
promote_when: >-
  A second group pre-training an encoder for transfer at two or more output
  embedding widths above the hidden size, with more than one pre-training
  seed per width, at matched pre-training compute, and against the rival
  use of the same compute in extra layers dropped before fine-tuning
  (SOTA-509). What would not count: a larger model that ships a wide
  output embedding among other changes, as RemBERT does.
consensus: unreplicated
consensus_note: >-
  One group (LIT-870), one pre-training run per width, three widths, in a
  multilingual encoder and again in English. Monotone on every task in both.
  The same paper's English appendix has a cheaper alternative beating it.
  No other group in the record has tried it.
title: 'In an encoder pre-trained for transfer, make the untied output embedding wider than the hidden size; it is discarded before fine-tuning'
version: 1
tags:
- model-architecture
- representation-learning
- adaptation-and-tuning
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-870 (Chung et al.), Table 4 (multilingual) and Table 13 (English).
- LIT-870
introduced_by:
- LIT-870
compared_against:
# The same paper ran extra discarded layers against a wider output
# embedding, in both languages (Tables 5 and 13).
- SOTA-509
implementations: []
summary: >-
  Chung et al. (2020), [LIT-870](../literature.d/LIT-870.md). With a 128-wide input table, widening the
  untied output embedding from 128 to 768 to 3072 lifted a six-task XTREME
  average from 56.6 to 60.2 to 61.8 at the same 100M fine-tuning
  parameters, monotone on every task. English BERT-Base repeats the trend
  (MNLI 75.9, 77.5, 79.5). The extra width costs only pre-training: it is
  thrown away with the output embedding. Single pre-training runs, and in
  English three extra layers dropped after pre-training did better.
---
<!-- pattern-ok-file: retired-citations SOTA-509 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-510: In an encoder pre-trained for transfer, make the untied output embedding wider than the hidden size; it is discarded before fine-tuning

## What to do

In a masked-language-model encoder whose output embedding is used only in
pre-training, untie it from the input embedding, project the final hidden
state up to a width larger than the hidden size (the paper uses up to 4×,
3072 for d = 768), and compute the output logits there. After pre-training,
drop the projection and the output table with it. The model you fine-tune
and serve is the same size as without the change.

## Why

**Wider was better at every width and on every task.** [LIT-870](../literature.d/LIT-870.md) (Table 4)
pre-trains three mBERT-shaped encoders (12 layers, d = 768, 120k
vocabulary, 26B tokens) with a 128-wide input table and output widths 128,
768 and 3072. Each has 100M fine-tuning parameters. The six-task XTREME
average is 56.6, 60.2 and 61.8; XNLI 68.1, 70.4, 71.1; XQuAD EM 38.6, 43.9,
45.3; TyDi-GoldP EM 32.2, 37.8, 39.4. Every task rises at each step. The
English appendix (Table 13, BERT-Base, 30k vocabulary, input 128) repeats
it: MNLI 75.9, 77.5, 79.5 and SQuAD 75.5/84.2, 77.5/85.5, 78.4/86.2, where
3072 recovers the coupled BERT-Base reproduction on SQuAD (78.4/86.2) at 89M
rather than 110M fine-tuning parameters, and trails it on MNLI (79.5
against 79.8).

**Why it might work is correlational.** The paper's account (§6) is that a
wide output layer takes masked-language-model-specific work off the top
transformer layers, leaving them more transferable. With wider outputs, MLM
accuracy rises (59.0, 60.7, 62.3), probing scores rise slightly (86.9,
87.1, 87.4), and removing the last layer before fine-tuning stops helping
(Figure 1). Each width is one pre-trained model, and no experiment
intervenes on the proposed cause.

## Conditions

- **The rival use of the same budget beat it in English.**
  [SOTA-509](SOTA-509.md) files the alternative [LIT-870](../literature.d/LIT-870.md) tested: pre-train extra
  layers and drop them. In English (Table 13), 15 layers dropped to 12
  scored MNLI 80.1 and SQuAD 78.7/86.3 at 114M pre-training parameters,
  above output width 3072 at 181M. In the multilingual model (Table 5), 23
  layers dropped to 12 lost to output width 768 at equal pre-training
  parameters on average (58.0 against 60.2) and on all three QA tasks, and
  won XNLI (71.2 against 70.4). The paper's claim that a wider output
  embedding "outperforms other capacity expansion strategies" rests on the
  multilingual table alone.
- **The cost is pre-training compute, which is not reported.** Pre-training
  parameters go 115M, 192M, 469M across the three widths. With a 120k
  vocabulary the output matrix multiply grows with the width, so the 3072
  arm's softmax is four times the 768 arm's. Nothing here is matched on
  pre-training FLOPs.
- **Encoders only.** In a decoder-only model the output embedding is the
  last layer at inference, so its width is paid on every generated token.
  The paper says it considered encoders only.
- **Single pre-training runs, three widths, one scale.** The 768 → 3072
  step is 1.6 points on one run each.

## Source

Chung, Févry, Tsai, Johnson and Ruder (2020), [LIT-870](../literature.d/LIT-870.md) — Tables 4, 5, 8, 9
and 13, §6.

## Known implementations

- RemBERT ([LIT-870](../literature.d/LIT-870.md), §5): output width 1536 at hidden width 1152
