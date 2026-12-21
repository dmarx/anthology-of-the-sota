---
number: 575
status: Proposed
formerly:
- SOTA-tmpn11k8
promote_when: >-
  An encoder-decoder above 1B parameters trained for translation with the
  three matrices shared and with the encoder's input embedding separate
  (the decoder's two still tied), at equal non-embedding size and equal
  tokens, with more than one seed per arm, scored on BLEU or a learned
  metric and on held-out loss. For a model meant for transfer, the same
  pair fine-tuned on a named suite with seeds. What would not count: a
  translation model report that shares all three and does not run the
  other arm, which is adoption, or a decoder-only result, which has no
  encoder to share with.
consensus: emerging
consensus_note: >-
  Two independent groups agree on translation. Press and Wolf (LIT-882)
  found the three-way tie no worse than the untied baseline in two
  language pairs at about half the parameters, and Narang et al. (LIT-711)
  found the T5 baseline, which shares all three, level on WMT'14 En-De
  with every arm that unties one of them. On transfer they do not agree
  with themselves: in LIT-711 untying the encoder's embedding from the
  decoder's raised SuperGLUE by 3.2 points, one fine-tuning run. Every
  arm in both papers is a single run except LIT-711's early loss. T5
  ships the three-way tie, which is adoption (DP-005).
title: 'In an encoder-decoder translation model with a joint subword vocabulary, share one embedding matrix across the encoder input, the decoder input and the decoder output'
version: 1
tags:
- model-architecture
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-882 (Press and Wolf) proposed the three-way tie and measured it
# against the untied and decoder-tied baselines in two attention NMT models.
# LIT-711 (Narang et al.) untied the T5 baseline's three-way tie in each
# of the three ways at 223M, with WMT'14 En-De BLEU, loss and transfer.
- LIT-882
- LIT-711
introduced_by:
# Three-way weight tying is named and first proposed in Press and Wolf,
# motivated by the share of subwords common to both languages.
- LIT-882
extends:
- SOTA-469
implementations:
- 'T5 / Mesh TensorFlow'
summary: >-
  Press and Wolf (2016), [LIT-882](../literature.d/LIT-882.md). Over a BPE vocabulary learned on both
  languages, use one matrix as the encoder's input embedding, the
  decoder's input embedding and the decoder's softmax. In two attention
  NMT models it cut parameters by about 52% at test BLEU 33.46 against
  33.13 (EN→FR) and 17.15 against 16.79 (EN→DE). Narang et al. ([LIT-711](../literature.d/LIT-711.md))
  untied T5's three-way tie every way at 223M and none beat it on WMT'14
  En-De by more than 0.05 BLEU, though separating the encoder's embedding
  raised SuperGLUE by 3.2 points. Single runs.
---
<!-- pattern-ok-file: retired-citations SOTA-469 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-575: In an encoder-decoder translation model with a joint subword vocabulary, share one embedding matrix across the encoder input, the decoder input and the decoder output

## What to do

When you train an encoder-decoder for translation:

1. Learn one subword vocabulary on the union of the source and target
   text, so most subwords are shared between the two languages.
2. Use one V × d matrix for all three vocabulary roles: the encoder's
   input embedding, the decoder's input embedding and the decoder's output
   projection.

This extends the two-matrix tie of [SOTA-469](SOTA-469.md) (decoder input to decoder
output) to the encoder's input as well. It needs the encoder and decoder
embedding widths to be equal, and it saves a second V × d matrix on top of
the one the decoder tie saves.

## Why

**Press and Wolf proposed it and found it cost no BLEU.** [LIT-882](../literature.d/LIT-882.md)'s Table 8
trains DL4MT attention models (hidden 1000, embeddings 500, Adadelta, 300K
updates) with BPE learned on both languages, 89,500 merges. 85K of the 94K
subwords are shared between English and French, 80K of 94K between
English and German (Table 1), which is what makes one matrix reasonable.

| Pair | Arm | Parameters | Validation BLEU | Test BLEU |
|---|---|---|---|---|
| EN→FR | Untied | 168M | 29.49 | 33.13 |
| EN→FR | Decoder tied | 122M | 29.47 | 33.26 |
| EN→FR | Three-way tied | 80M | 29.43 | 33.46 |
| EN→DE | Untied | 165M | 20.96 | 16.79 |
| EN→DE | Decoder tied | 119M | 21.09 | 16.54 |
| EN→DE | Three-way tied | 79M | 21.02 | 17.15 |

The three-way tie removes about 52% of the parameters, and every BLEU
difference is within a third of a point. One run per arm.

**Narang et al. untied it every way, at equal parameters where it can
be.** [LIT-711](../literature.d/LIT-711.md)'s T5 baseline is an encoder-decoder that shares all three
matrices. Its Table 1 untied them in pairs at 223M, holding the rest of
the model and its hyperparameters fixed. WMT'14 En-De is trained from
scratch with a 37,000-token joint BPE vocabulary, 150K steps; the other
columns are C4 pre-training followed by fine-tuning.

| Arm | Parameters | Early loss (5 seeds) | Final loss | WMT En-De | SuperGLUE |
|---|---|---|---|---|---|
| All three shared (baseline) | 223M | 2.182 ± 0.005 | 1.838 | 26.62 | 71.66 |
| Encoder and decoder inputs shared, decoder output separate | 248M | 2.192 ± 0.002 | 1.840 | 26.49 | 71.70 |
| Decoder input and output shared, encoder separate | 248M | 2.187 ± 0.007 | 1.827 | 26.67 | 74.86 |
| All three separate | 273M | 2.195 ± 0.005 | 1.834 | 26.48 | 72.99 |

On translation, the one task here that matches this practice, the
three-way tie is within 0.05 BLEU of the best arm and ahead of the fully
untied model, at 50M fewer parameters. Its early pre-training loss is the
lowest of the four, inside one standard deviation of the decoder-tied
arm. Two groups, two codebases and three language pairs agree.

## Conditions

- **Not settled for transfer.** In [LIT-711](../literature.d/LIT-711.md) the arm that separates the
  encoder's embedding from the decoder's, keeping the decoder's own tie,
  scored 74.86 on SuperGLUE against the baseline's 71.66, at 25M more
  parameters, and the paper's summary says untying helped. That is one
  fine-tuning run, and SuperGLUE moves by similar amounts in the same
  table between arms whose loss is level (GeLU 75.79 at 1.838), so the
  gap may be noise. XSum is level (17.74 against 17.78) and WebQuestions,
  a small set, favours the separate encoder (24.87 against 23.02). For an
  encoder-decoder pre-trained for transfer, the record has one result
  against the tie and none for it.
- **A joint vocabulary with most of it shared.** Both papers' translation
  pairs are European languages whose subwords overlap by 85–90%. Nothing
  tests a pair with disjoint scripts, where one matrix would hold two
  vocabularies side by side and the parameter saving would come with no
  shared rows.
- **Small and old models.** 79M–273M parameters, recurrent in [LIT-882](../literature.d/LIT-882.md) and
  a transformer in [LIT-711](../literature.d/LIT-711.md). Nothing above 273M.
- **Single runs on BLEU.** Every BLEU and fine-tuning number in both
  papers is one run. Only [LIT-711](../literature.d/LIT-711.md)'s early pre-training loss has seeds,
  and it is the C4 objective, not translation.
- **Count parameters both ways.** The shared model is much smaller
  all-in and identical in non-embedding size. [LIT-711](../literature.d/LIT-711.md)'s 248M rows are the
  only equal-parameter comparison, and they compare two two-way ties, not
  the three-way tie against an untied model of its size.

## Source

Press and Wolf (2016), [LIT-882](../literature.d/LIT-882.md) — Tables 1 and 8, §3. Read as [NOTE-439](../notes.d/NOTE-439.md).
Narang et al. (2021), [LIT-711](../literature.d/LIT-711.md) — Table 1, the embedding-sharing rows.

## Known implementations

- T5 ([LIT-711](../literature.d/LIT-711.md)'s baseline) shares all three.
