---
status: Active
title: 'Rethinking Embedding Coupling in Pre-trained Language Models'
version: 1
tags:
- model-architecture
- representation-and-encoding
- adaptation-and-tuning
- representation-learning
- analysis-and-evaluation
date: '2026-12-09'
published: '2020-10-24'
arxiv: '2010.12821'
first_author: 'Chung'
keywords:
- 'embedding-coupling'
- 'weight-tying'
- 'decoupled-embeddings'
- 'output-embedding-size'
- 'factorized-embedding'
- 'parameter-reallocation'
- 'multilingual'
- 'masked-language-modeling'
- 'rembert'
- 'xtreme'
- 'transferability'
implementations:
- RemBERT
extends:
- LIT-670
compared_against:
- LIT-668
summary: >-
  Chung, Févry, Tsai, Johnson and Ruder (2020), [ARXIV-2010.12821](https://arxiv.org/abs/2010.12821), ICLR 2021.
  Encoder-only MLM, mBERT architecture (12 layers, d = 768, 120k vocabulary,
  177M parameters, 26B Wikipedia tokens), one pre-training run per arm and
  three fine-tuning runs averaged on XTREME dev sets. Untying at equal width
  moves the six-task average 62.3 → 62.7. Shrinking the input embedding to
  128 costs 2.1 points (60.2), and spending the 77M saved on 23 layers gives
  66.2 at 178M fine-tuning parameters. That comparison matches fine-tuning
  parameters, not compute: the winner runs about twice as many layers per
  token. At input width 128, widening the output embedding (discarded after
  pre-training) from 128 to 3072 lifts the average 56.6 → 61.8. The paper's own English table has three discarded
  layers beating it.
---

<!-- inactive-ok-file: SOTA-293 — Proposed; cited as related work, its status noted where it bears -->
# LIT-tmpdm53d: Rethinking Embedding Coupling in Pre-trained Language Models

Chung, Févry, Tsai, Johnson and Ruder (2020), Google Research and DeepMind,
[ARXIV-2010.12821](https://arxiv.org/abs/2010.12821). Submitted 24 October 2020. The record read arXiv v1, marked
"Preprint. Under review". The paper appeared at ICLR 2021, and that version
was not compared with v1. The paper promises to release the RemBERT
checkpoint and code (§5).

## Key takeaways

- **The setting is an encoder whose output embedding is thrown away**
  (§1, footnote 2). Everything here is masked language modelling followed by
  fine-tuning, where the output embedding is used only in pre-training. The
  paper sets encoder-decoder models aside. A decoder-only language model
  keeps its output embedding for every token it generates, so the paper's
  central move, putting capacity where it will be discarded, has no direct
  analogue there
- **Untying at equal width is a small, uneven gain** (Table 2): average 62.3
  coupled against 62.7 decoupled, with NER and PAWS-X lower. Pre-training
  parameters rise from 177M to 269M. MLM accuracy 61.1 → 61.6 (Table 8). One
  pre-training run each. The paper concludes that naive decoupling "does
  not greatly affect the performance" and moves on to what untying
  permits: different widths
- **Input width can be cut, at a price** (Tables 3, 6). With the output
  embedding kept at 768, an input embedding of 128 (projected up to 768)
  takes fine-tuning parameters from 177M to 100M and the average from 62.3
  to 60.2. The mirror arm, input 768 and output 128, scores 60.1, so the
  output side is the one that matters, by 0.1 on one run. The introduction
  and conclusion call the input cut "safe"
- **Spend the saved 77M on layers** (Table 6): 23 layers at d = 768 reach
  66.2 at 178M fine-tuning parameters, against 62.3 for the 177M baseline,
  +3.9. Widening to d = 1024 instead gives 64.5 at 168M. Fine-tuning
  parameters are matched. Pre-training parameters (270M against 177M) and
  compute are not. A 23-layer encoder does about twice the per-token work
  of a 12-layer one, at fine-tuning and at inference
- **A wider output embedding helps after it is discarded** (Table 4, input
  128): output widths 128, 768 and 3072 give 56.6, 60.2 and 61.8, every task
  monotone, at 100M fine-tuning parameters each. On English BERT-Base
  (Table 13, 30k vocabulary) output 3072 recovers the coupled baseline on
  SQuAD (78.4/86.2) and trails it on MNLI, 79.5 against 79.8
- **Not the best way to add discardable capacity in English** (Table 13).
  Pre-training 15 layers and dropping 3 gives MNLI 80.1 and SQuAD
  78.7/86.3 at 114M pre-training parameters, above output width 3072 at
  181M. Pre-training 24 and dropping 12 gives 79.0. The introduction says a
  wider output embedding "outperforms other capacity expansion strategies".
  The multilingual comparison behind that (Table 5) tests one alternative,
  23 layers dropped to 12, which wins XNLI (71.2 against 70.4) and loses
  question answering
- **The mechanism is correlational** (§6). Larger output width goes with
  output embeddings that score worse on word similarity, higher MLM
  accuracy (59.0, 60.7, 62.3), last layers that hurt less to keep
  (Figure 1, XNLI only), probing averages of 86.9, 87.1 and 87.4, and better
  English-German nearest-neighbour retrieval at layers 7–11. Each is one
  pre-trained model per width, and no experiment intervenes on the
  proposed cause
- **ALBERT's factorized embedding fails multilingually** (Table 12): coupled
  E = 128 costs XNLI 2.6 points (70.7 → 68.1) at 120k vocabulary, against
  0.8 MNLI in ALBERT's own 30k English table
- **RemBERT** (§5, Table 7, Appendix A.7): 32 layers at d = 1152, vocabulary
  250k, input width 256, output 1536, 110 languages from Wikipedia and Common
  Crawl, 1.8T tokens. 575M fine-tuning and 995M pre-training parameters.
  XTREME average 75.4 against XLM-R's 71.4 (XLM-R: 559M, 100 languages,
  6.3T tokens). Data, language set, depth, width and tokenizer all differ,
  so this is a comparison of two models, not of the technique

## Standing in the anthology

**Filed as the record's only controlled measurement of embedding tying and
of embedding width in a transformer pre-trained for transfer**, and
filed for the coordinated reading on tying and vocabulary size. It extends
[LIT-670](LIT-670.md), the BERT paper. Its baseline is the multilingual BERT model released
with BERT, rebuilt (12 layers, d = 768, coupled 120k embeddings), and
RemBERT is that model rebalanced. It is compared against [LIT-668](LIT-668.md), ALBERT,
directly: Appendix A.5 runs ALBERT's factorized embedding, a shared 128-wide
embedding projected to the hidden width, on the multilingual baseline and
finds XNLI falls 2.6 points, where ALBERT reported 0.8 on English MNLI with
a 30k vocabulary. The paper's own fix is to factorize only the input side.

**What it measures on tying, and what it does not.** The tying result is one
pair of runs: untied at equal width is +0.4 on average, mixed across tasks,
at a cost of 92M pre-training parameters. That is weak evidence for untying,
in the same direction as [LIT-711](LIT-711.md)'s encoder-decoder result. It is not the
paper's subject. The paper's subject is that untying frees the two widths,
and its gains come from shrinking the input table and widening the
discarded output table. Neither move has a decoder-only reading, because a
decoder's output embedding is the model's last layer at inference. The paper
says it considered only encoders (footnote 2).

**What it does not measure on vocabulary size.** Every controlled run uses
120k (or 30k for English). The paper never varies the vocabulary. Table 1
shows coupled embeddings at 47–71% of multilingual models' parameters, which
motivates the work, and Table 12's 0.8 against 2.6 contrast puts two
vocabularies in different papers, models and tasks side by side. Neither is
a vocabulary-size result.

**What the abstract and conclusion compress** ([DP-010](../../docs/design-principles.md#dp-10)). "Input embeddings
can be safely reduced" holds only after the saved parameters are spent: on
its own, the reduction costs 2.1 points (Table 6). "Dramatically better
performance … with the same number of parameters during fine-tuning" is
parameter-matched and not compute-matched. The 77M moved out of an
embedding lookup, which costs no FLOPs, and into eleven Transformer layers,
which do. Appendix A.1 argues parameter count is the right efficiency
measure because performance rises with it. A lookup table and a layer are
not the same kind of parameter. [SOTA-293](../practices.d/SOTA-293.md) asks tiny-model reports to count
embedding parameters, because leaving them out hides most of the model.
This paper shows the all-in count misleading the other way: 177M and 178M
all-in, with 77M of the first in a lookup table, are not the same model in
compute. "Outperforms other capacity
expansion strategies" is one alternative tested in the main text, and the
English appendix has a better one. RemBERT's "3.5× fewer tokens" compares
models that differ in everything else. By the record's arithmetic (12·L·d²
for the layers), RemBERT's stack is about 1.7× XLM-R's per token, so the
pre-training compute gap is closer to 2× than 3.5×. Every number is a
single pre-training run, with fine-tuning averaged over three seeds and no
variance reported.
