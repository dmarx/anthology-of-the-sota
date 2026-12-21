---
number: 509
status: Proposed
formerly:
- SOTA-tmp7mw2r
promote_when: >-
  A second group pre-training an encoder for transfer with a few extra top
  layers that are dropped before fine-tuning, against the same model
  without them and against a wider discarded output embedding
  (SOTA-510) at matched pre-training compute, with more than one
  pre-training seed per arm, in more than one language setting. What would
  not count: a layer-dropping result on a model that was never trained to
  have its top layers removed, such as post-hoc depth pruning, which is a
  different claim.
consensus: unreplicated
consensus_note: >-
  One English pre-training run per arm and one multilingual run, from one
  group (LIT-870), whose authors tested it as the alternative to their own
  proposal and preferred the other. No other group in the record has
  tried it.
title: 'To add pre-training capacity to an encoder that is discarded before fine-tuning, pre-train a few extra top layers and drop them'
version: 1
tags:
- model-architecture
- adaptation-and-tuning
- representation-learning
date: '2026-12-10'
source:
# LIT-870 (Chung et al.), Table 13 (English) and Table 5 (multilingual).
- LIT-870
introduced_by:
# Tested by Chung et al. as the alternative to a wider output embedding.
- LIT-870
compared_against:
# The same paper ran this against a wider output embedding.
- SOTA-510
implementations: []
summary: >-
  Chung et al. (2020), [LIT-870](../literature.d/LIT-870.md), Table 13. An English BERT-Base with a
  128-wide input table, pre-trained with 15 layers and fine-tuned with the
  bottom 12, scored MNLI 80.1 and SQuAD 78.7/86.3 at 114M pre-training
  parameters, above the same model pre-trained with 12 (75.9) and above a
  3072-wide output embedding at 181M (79.5). Dropping 12 of 24 did less
  well (79.0). Multilingually, 11 of 23 dropped lost question answering.
  Single runs.
---
<!-- pattern-ok-file: retired-citations SOTA-510 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-509: To add pre-training capacity to an encoder that is discarded before fine-tuning, pre-train a few extra top layers and drop them

## What to do

When pre-training a masked-language-model encoder for transfer, pre-train it
with a few more transformer layers than you will fine-tune (three on top of
twelve in the evidence), and discard the top ones before fine-tuning. The
fine-tuned model is the size you wanted. Keep the number dropped small: in
the evidence, dropping half the layers did worse than dropping a quarter,
and in a multilingual model dropping nearly half hurt question answering.

## Why

**In English, three dropped layers beat every other arm.** [LIT-870](../literature.d/LIT-870.md)'s
Table 13 pre-trains English BERT-Base variants with a 128-wide input table
and fine-tunes 89M parameters in each:

| Pre-training | PT params | MNLI | SQuAD EM/F1 |
|---|--:|--:|--:|
| 12 layers, output 128 | 93M | 75.9 | 75.5/84.2 |
| 12 layers, output 768 | 112M | 77.5 | 77.5/85.5 |
| 12 layers, output 3072 | 181M | 79.5 | 78.4/86.2 |
| 15 layers, top 3 dropped | 114M | 80.1 | 78.7/86.3 |
| 24 layers, top 12 dropped | 178M | 79.0 | 77.8/85.5 |
| BERT-Base reproduction, coupled, 110M fine-tuned | 110M | 79.8 | 78.4/86.2 |

The 15-layer arm is the best row in the table, including the full-size
coupled model. The layer arms' output width is not printed; their
pre-training parameter counts match the 128-wide output row plus the extra
layers, so they appear to be built on it, which makes the gain over that
row (75.9 → 80.1) the cleanest reading.

**Multilingually the result is mixed.** Table 5 pre-trains the 120k-vocabulary
encoder with 23 layers and fine-tunes the bottom 12, at 193M pre-training
parameters against 192M for output width 768. It wins XNLI (71.2 against
70.4) and PAWS-X (85.0 against 84.9), and loses NER and all three QA tasks
(XQuAD EM 38.8 against 43.9), for an average of 58.0 against 60.2. It is
still above the 128-wide output model it appears to be built on (56.6,
Table 4). The paper attributes the QA loss to semantic information in the
dropped top layers. It chose the wider output embedding ([SOTA-510](SOTA-510.md)) on
this table and did not try fewer dropped layers multilingually.

## Conditions

- **One English run per arm.** The best arm is one pre-training run,
  fine-tuned three times, on two tasks.
- **How many to drop is not settled.** 3 of 15 helped in English. 12 of 24
  helped less, and 11 of 23 cost the multilingual model its QA scores.
  No other count was tried.
- **Pre-training compute rises with the extra layers** (about 25% more
  layer compute for 15 against 12). The comparison is matched on fine-tuning
  parameters, as everything in this paper is. In pre-training parameters
  the 15-layer arm (114M) costs about what output width 768 does (112M)
  and far less than output width 3072 (181M).
- **Encoders only**, where the top of the pre-trained network is not what
  is fine-tuned. It says nothing about pruning layers from a trained
  decoder, which is a different question.

## Source

Chung, Févry, Tsai, Johnson and Ruder (2020), [LIT-870](../literature.d/LIT-870.md) — Tables 4, 5 and 13.

## Known implementations

-
