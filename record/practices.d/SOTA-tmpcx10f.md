---
status: Proposed
promote_when: >-
  A second group compressing an encoder for a specialized domain this way,
  on a model other than BERT-base, reporting variance across runs, an arm
  where the original tokenizer receives the same in-domain masked-language
  epoch, and latency or throughput measured at a stated batch size and
  padding scheme (SOTA-tmp9sqkn). What would not count: a size reduction
  computed from the number of embedding rows removed, which is arithmetic,
  or a speedup whose measurement is not described.
consensus: unreplicated
consensus_note: >-
  One group, one paper (LIT-tmpnfi8d). The mean-of-pieces initialization it
  uses has since become the baseline other tokenizer-transfer papers beat
  zero-shot, which is adoption of the initializer and says nothing about
  using a smaller domain tokenizer to compress a model.
title: 'To shrink a BERT-size encoder for one specialized domain, fit a smaller tokenizer to the domain text, transfer the embeddings by the mean of the pieces, retrain briefly, and choose the vocabulary size on validation'
version: 1
tags:
- inference-optimization
- representation-and-encoding
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmpnfi8d (Fast Vocabulary Transfer) fits in-domain tokenizers at four
# sizes to three English tasks, transfers BERT-base by the mean of pieces or
# at random, and reports F1, parameter count and speedup together.
- LIT-tmpnfi8d
introduced_by:
# FVT states vocabulary transfer as a compression method. Samenko et al.'s
# VIPI (2021), which it simplifies, transferred to domain tokenizers for
# accuracy, not size, and is not in the record.
- LIT-tmpnfi8d
extends:
# The transfer step is SOTA-tmpbut5w's initialization; with random rows
# instead the same compression lost up to 8.2 F1 more.
- SOTA-tmpbut5w
implementations: []
summary: >-
  An encoder adapted to one narrow domain carries a general vocabulary it
  mostly does not use. Fitting a tokenizer to the task text, giving each new
  token the mean of its old pieces' embeddings, and training one in-domain
  epoch before fine-tuning cost BERT-base 0.03–1.56 F1 at full vocabulary size
  and shortened inputs by up to 32% ([LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md)). At a quarter of the vocabulary
  the model is 15% smaller by count, at −0.5 F1 on medical text, +0.1 on legal
  and −3.3 on news NER. Three tasks, means of three runs, and speedups whose
  measurement is not described.
---
<!-- inactive-ok-file: SOTA-293, SOTA-294, SOTA-tmp9sqkn — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpcx10f: To shrink a BERT-size encoder for one specialized domain, fit a smaller tokenizer to the domain text, transfer the embeddings by the mean of the pieces, retrain briefly, and choose the vocabulary size on validation

## What to do

When a BERT-size encoder will serve one specialized domain and its size or
input length matters:

1. **Fit a tokenizer to the domain text**, at the original vocabulary size
   and at a few smaller ones.
2. **Transfer the embeddings**: a token both vocabularies share keeps its row;
   a new token gets the mean of the embeddings of the pieces the old tokenizer
   splits it into ([SOTA-tmpbut5w](SOTA-tmpbut5w.md)).
3. **Train one epoch of masked-language modelling on the in-domain text**,
   then fine-tune on the task.
4. **Choose the vocabulary size on validation.** Smaller was not reliably
   worse, and the cost depends on the domain.

Expect the most from the most specialized text, and check a general-domain
task before assuming it pays there.

## Why

**On specialized text it nearly matches the original and shortens inputs.**
[LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md) fitted in-domain tokenizers at 100%, 75%, 50% and 25% of BERT-base
cased's 28,996 tokens on three English tasks. With the original tokenizer F1
was 90.80 on ADE (medical), 80.93 on LEDGAR (legal) and 89.43 on CoNLL03
(news NER). With the transferred model (Table 2, means of three runs):

| | T100 | T75 | T50 | T25 |
|---|--:|--:|--:|--:|
| ADE | 90.77 | 90.40 | 90.07 | 90.27 |
| LEDGAR | 80.60 | 80.93 | 80.93 | 81.03 |
| CoNLL03 | 87.87 | 87.90 | 86.87 | 86.17 |

Inputs got shorter in proportion to how specialized the text is (Table 1):
ADE from 31 to 21 tokens per example at T100, LEDGAR from 155 to 131, CoNLL03
from 19 to 17. The model shrinks only as the vocabulary does: 0% at T100,
5.1%, 10.3% and 15.4% at T25 (Table 5), the embedding rows removed.

**The transfer step is what makes it work.** With random rows for the new
tokens, the same tokenizers and training gave ADE 82.57 and CoNLL03 84.53 at
T100, behind the mean in all 24 cells, by up to 8.2 points without
distillation (Table 2). That initialization is [SOTA-tmpbut5w](SOTA-tmpbut5w.md)'s default, and
this practice would not stand without it.

**Smaller was not reliably worse.** LEDGAR rose from 80.60 at T100 to 81.03 at
T25, and ADE was lowest at T50. The paper concludes that vocabulary size
"should be considered as a hyperparameter". The differences are under a
point, from means of three runs with no variance reported, so the evidence is
for "do not assume smaller is worse" and not for any particular size.

## Conditions

**It does not pay on general text.** CoNLL03 is news, close to BERT's own
pretraining text. It lost 1.56 at T100 and 3.26 at T25, and its inputs
shortened by only 11%. The paper's "marginally compromising on performance"
holds on ADE and LEDGAR.

**The speed is not measured in a way anyone could repeat.** Table 5 reports
1.40×, 1.21× and 1.07× at T100 for ADE, LEDGAR and CoNLL03, and 0.99× for
CoNLL03 at T25, with no hardware, batch size or padding scheme given. On LEDGAR
both tokenizers average above the 128-token cap, so its speedup cannot come
only from shorter inputs. Treat the speed as unmeasured ([SOTA-tmp9sqkn](SOTA-tmp9sqkn.md)). The
2.76× the abstract reports adds a six-layer distilled student, and no row
isolates the vocabulary's part of it.

**The size saving is small and only at small vocabularies.** 15% at a quarter
of the vocabulary, a parameter count, on a model whose input embedding is 21%
of its parameters. For a model where the embedding is a smaller share, the
saving is smaller ([SOTA-293](SOTA-293.md) on counting it).

**One model, one language, three tasks.** BERT-base cased. Whether the
original-tokenizer baseline also received the in-domain epoch is not stated;
if not, every transferred arm carries a task-adaptive pretraining step the
baseline lacked. The epoch itself is kept on unreported preliminary
experiments.

**Not the from-scratch case.** [SOTA-294](SOTA-294.md) fits a small tokenizer to a narrow
corpus for a model trained from scratch. This practice adapts a trained model.
They agree in direction and neither is evidence for the other.

## Source

Gee, Zugarini, Rigutini and Torroni (2024), [LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md), read as [NOTE-tmprjj66](../notes.d/NOTE-tmprjj66.md).

## Known implementations

-
