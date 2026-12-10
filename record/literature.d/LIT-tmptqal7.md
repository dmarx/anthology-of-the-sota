---
status: Deferred
status_note: seeded from the abstract on 2026-12-10; §2–4.3 skimmed and on record as NOTE-tmphl3jn; not read in full
title: 'Attention is Not Only a Weight: Analyzing Transformers with Vector Norms'
version: 1
tags:
- analysis-and-evaluation
- attention-techniques
date: '2026-12-10'
published: '2020-04-21'
arxiv: '2004.10102'
first_author: 'Kobayashi'
keywords:
- 'attention analysis'
- 'norm-based analysis'
- 'interpretability'
- 'BERT'
- 'word alignment'
implementations: []
summary: >-
  Kobayashi et al. (2020), [ARXIV-2004.10102](https://arxiv.org/abs/2004.10102), EMNLP 2020. An attention head's output sums the attention weights times transformed input vectors, so the weights alone are only one of two factors; the paper proposes reading ‖α f(x)‖, the norm of the weighted vector each position contributes, where f(x) is the value projection followed by the output projection. The abstract claims that read this way BERT pays little attention to special tokens, contrary to weight-based studies, and that a translation transformer's attention yields reasonable word alignments.
---
<!-- inactive-ok-file: NOTE-tmphl3jn, SOTA-tmp3qq5b — Proposed/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmptqal7: Attention is Not Only a Weight: Analyzing Transformers with Vector Norms

Goro Kobayashi, Tatsuki Kuribayashi, Sho Yokoi, Kentaro Inui (2020), *EMNLP 2020* — [ARXIV-2004.10102](https://arxiv.org/abs/2004.10102)

## Key takeaways

- Claimed: attention weights are only one of two factors that determine an
  attention head's output; the other is the norm of the transformed input
  vectors.
- Proposed (§3): "norm-based analysis", measuring ‖α_ij f(x_j)‖ with
  f(x) = (x W_V + b_V) W_O, in place of reading α alone.
- Claimed: under norm-based analysis BERT pays poor attention to special
  tokens such as [SEP], contrary to weight-based studies; the large weights
  on [SEP] go with small ‖f(x)‖, which the authors read as support for the
  "no-op" interpretation (§4.2).
- Claimed: α and ‖f(x)‖ are negatively correlated on [CLS], [SEP], periods
  and commas, and ‖f(x)‖ correlates with word frequency (Spearman 0.75)
  while α does not (§4.2–4.3).
- Claimed: reasonable word alignments can be extracted from a transformer
  translation model's attention under norm-based analysis.

*Seeded from the abstract, with the method and the BERT [SEP] analysis read. What follows is what the work says about itself.*

The paper argues that interpreting attention by its weights assumes every
input vector is the same size, and that the assumption fails exactly on
the positions weight-based studies found most attended. It reanalyses
earlier findings about BERT with the vector norm included and extends the
analysis to a translation model.

## Standing in the record

Registered as the origin of [SOTA-tmp3qq5b](../practices.d/SOTA-tmp3qq5b.md), which recommends reading an
attention pattern weighted by the size of what each source position
contributes, and holds this paper as its `introduced_by`. It proposed the
reading in 2020, before the framework paper ([LIT-tmp5kwmu](LIT-tmp5kwmu.md)) the practice
also cites, and with the premise the practice rests on: heavily attended
special tokens contribute small vectors. It weights by the norm of the
vector after the output projection, not of the value vector alone, the
distinction that practice's Conditions raise. `Deferred` because nobody has
read it in full here, not on merit. The skim of its method and BERT
analysis is [NOTE-tmphl3jn](../notes.d/NOTE-tmphl3jn.md) (`Skimmed`).
