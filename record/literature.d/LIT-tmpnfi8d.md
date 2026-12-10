---
status: Active
title: 'Fast Vocabulary Transfer for Language Model Compression'
version: 1
tags:
- representation-and-encoding
- inference-optimization
- adaptation-and-tuning
date: '2026-12-09'
published: '2024-02-15'
arxiv: '2402.09977'
first_author: 'Gee'
keywords:
- 'vocabulary-transfer'
- 'fast-vocabulary-transfer'
- 'embedding-initialization'
- 'in-domain-tokenizer'
- 'vocabulary-size'
- 'model-compression'
- 'knowledge-distillation'
- 'bert'
- 'wordpiece'
implementations: []
summary: >-
  Gee, Zugarini, Rigutini and Torroni, [ARXIV-2402.09977](https://arxiv.org/abs/2402.09977). Fit a smaller
  tokenizer to the task's own text, give each new token the mean of the old
  embeddings of its old-tokenizer pieces (FVT), then one epoch of in-domain
  MLM and fine-tuning. On BERT-base cased, three English tasks, mean of 3
  runs: F1 within 0.04–1.75% of the original at full vocabulary size, and
  above random initialization of the new rows by 0.5–8.2 points. At a 25%
  vocabulary the embedding table shrinks the model 15%. Speedups of
  1.07–1.40× come with no description of how they were measured. The
  2.76× adds DistilBERT-style halving of the depth, and no row isolates
  the two.
---
<!-- inactive-ok-file: SOTA-247, SOTA-469, SOTA-tmpcx10f — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpnfi8d: Fast Vocabulary Transfer for Language Model Compression

Leonidas Gee, Andrea Zugarini, Leonardo Rigutini (Expert.ai and University
of Siena) and Paolo Torroni (University of Bologna), [ARXIV-2402.09977](https://arxiv.org/abs/2402.09977),
submitted 15 February 2024. The arXiv text names no venue. Later papers in
the record cite it as Gee et al. 2022 ([LIT-tmph0tqc](LIT-tmph0tqc.md)), which points to an
earlier publication the arXiv version does not mention. The record read v1,
whose only figures besides tables are a sketch, the sequence-length
histograms and a replot of the ADE rows. Read in full: [NOTE-tmprjj66](../notes.d/NOTE-tmprjj66.md).

## Key takeaways

- **The method** (§3): train a new tokenizer T_in on the in-domain dataset at
  a chosen vocabulary size. A token the old vocabulary also has keeps its
  old embedding. A new token is split by the *old* tokenizer and given the
  mean of those pieces' embeddings (Eq. 2). This is a simplification of
  Samenko et al.'s VIPI, which averages over all minimal partitions. Then
  one epoch of MLM on the in-domain data, then fine-tuning. The MLM stage is
  kept because "preliminary experiments" found it helped. No numbers are
  given for that
- **The setting** (§4.1): BERT-base cased, 28,996 WordPieces, about 108M
  parameters (433 MB). In-domain tokenizers at 100%, 75%, 50% and 25% of
  that size. Three English tasks: ADE (medical sentence classification,
  836 test examples), LEDGAR (legal provisions, 100 labels) and CoNLL03
  (news NER). Learning rate 3·10⁻⁵, batch 64, 10 epochs with early
  stopping, sequence length 64 (ADE, CoNLL03) or 128 (LEDGAR). Each
  configuration 3 runs, and only the mean is reported
- **Shorter sequences, most where the domain is most specialized** (Table
  1): average tokens per example, original against T100, ADE 31 → 21 (the
  "32%"), LEDGAR 155 → 131, CoNLL03 19 → 17. Shrinking the in-domain
  vocabulary gives some of that back: ADE 26 at T25
- **Mean against random initialization of the new rows** (Tables 2, 3; the
  random arm is called PVT). Without distillation, ADE 90.77 against 82.57
  at T100, LEDGAR 80.60 against 80.07, CoNLL03 87.87 against 84.53. FVT is
  ahead in all 24 cells, by 0.5 to 12.1 points. The gap is largest on the
  most specialized domain, ADE
- **Against the original tokenizer** (Table 2): ADE 90.80, LEDGAR 80.93,
  CoNLL03 89.43. FVT at T100 loses 0.03, 0.33 and 1.56 points. At T25 it
  loses 0.53 on ADE, gains 0.10 on LEDGAR and loses 3.26 on CoNLL03.
  Smaller vocabularies do not lose monotonically, and the paper concludes
  vocabulary size "should be considered as a hyperparameter"
- **Size is a count, not a measurement** (Table 5). The ΔSize column is the
  embedding rows removed: 25% of BERT's vocabulary is 16.7M parameters,
  15.4% of the model. At T100 the size does not change. The paper's
  "15%+ reduction ... with almost no loss in F1" (§4.3) is the T25 row
- **Speedup** (Table 5): FVT alone 1.40, 1.21 and 1.07× at T100 on ADE,
  LEDGAR and CoNLL03, and 0.99× on CoNLL03 at T25. The paper does not say
  what was timed, on what hardware, at what batch size, or whether inputs
  are padded to the fixed length. On LEDGAR both tokenizers average above
  the 128-token cap, so the 1.21× there is not explained by shorter padded
  inputs
- **With distillation** (§3.1, Tables 3, 5): a 6-layer DistilBERT-style
  student, distilled on general text and then again on the in-domain data,
  then FVT. Up to 2.76× and 39–55% smaller. Halving the layers alone is
  39.3% of the size, and the table has no distillation-only speed row, so
  how much of the 2.76× is the vocabulary cannot be read off. The ΔF1
  column is a percentage of the original F1, not points: Distil + T100 on
  CoNLL03 is −5.37%, 84.63 against 89.43

## Standing in the anthology

**Filed as the source of the mean-of-pieces initialization that later
tokenizer-transfer papers use as their baseline.** Zero-Shot Tokenizer
Transfer ([LIT-tmph0tqc](LIT-tmph0tqc.md)) runs FVT zero-shot on XLM-R and gets 68.4 average
XNLI accuracy against the original's 72.6 and its own hypernetwork's 71.2.
Dynamic tokenization ([LIT-tmpp6nq0](LIT-tmpp6nq0.md)) runs it at word-level merging and gets
68.2 against 71.1 on XNLI and 56.3 against 74.6 on UNER. Both of those
apply FVT without the in-domain MLM epoch that this paper always uses, so
they measure a different thing: FVT as a zero-shot initializer, where this
paper measures it as the starting point for training.

**What it does and does not show about averaging.** It is a controlled
comparison of the mean against random initialization, under training, on
one 108M encoder. It is not a comparison against anything better than
random, and it does not test a frozen model. So it does not bear on
[SOTA-247](../practices.d/SOTA-247.md)'s finding that mean initialization fails on a frozen Llama2-7B.
It does say the mean is a sound start when the model will be trained
afterwards.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Marginally compromising on
performance" holds on ADE and LEDGAR, not on CoNLL03 (−1.71% to −3.65%
relative F1 from VT alone, −5.4% to −7.0% with distillation). "Significant
reduction in model size" is 0% at T100 and 15% at T25, a parameter count.
"Inference time" rests on speedups whose measurement is not described. "VT
and KD are complementary" (§4.3) is stated as "no harm", though FVT costs
more on the distilled model on ADE (1.0 against 0.03 points) and CoNLL03
(2.27 against 1.56). "Orthogonal to other model compression methods" was
tested with distillation only. The vocabulary overlap between old and new
tokenizers, which decides how many rows the mean touches, is never
reported.

**On tying.** BERT's MLM output layer is tied to its input embedding, and
the paper says nothing about the output side. The downstream tasks discard
that layer. Nothing here bears on [SOTA-469](../practices.d/SOTA-469.md), or on how to initialize an
unembedding.

Its mean-against-random comparison is the primary source of [SOTA-tmpbut5w](../practices.d/SOTA-tmpbut5w.md), which makes the mean of a token's pieces the default initialization when a model will be trained after its tokenizer is changed.

[SOTA-tmpcx10f](../practices.d/SOTA-tmpcx10f.md) files its compression recipe as a practice: its Table 2 F1 at four vocabulary sizes, with the speedups of Table 5 treated as unmeasured.
