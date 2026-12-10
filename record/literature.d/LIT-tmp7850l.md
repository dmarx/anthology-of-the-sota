---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as the origin a filed practice's source attributes it to; not read
title: 'Training Language Models for Long-Span Cross-Sentence Evaluation'
version: 1
tags:
- training-optimization
- model-architecture
date: '2026-12-10'
published: '2019-12-01'
doi: '10.1109/ASRU46091.2019.9003788'
first_author: 'Irie'
keywords:
- 'language modeling'
- 'cross-sentence language modeling'
- 'training sequence construction'
- 'state carry-over'
- 'LSTM'
- 'Transformer'
- 'speech recognition'
implementations: []
summary: >-
  Irie et al. (2019), [DOI:10.1109/ASRU46091.2019.9003788](https://doi.org/10.1109/ASRU46091.2019.9003788), ASRU 2019. How training sequences are built for a language model is usually ignored, though it decides how the model behaves under different evaluation modes. Training LSTM and Transformer language models on several kinds of sequence, the abstract claims that back-propagating over concatenated sentences with the state carried over across sequences beats sentence-level training, in perplexity and in word error rate for cross-utterance speech recognition.
---
<!-- inactive-ok-file: SOTA-tmphph47 — Deferred; cited as related work, its status noted where it bears -->

# LIT-tmp7850l: Training Language Models for Long-Span Cross-Sentence Evaluation

Kazuki Irie, Albert Zeyer, Ralf Schlüter, Hermann Ney (2019), *IEEE ASRU 2019*, pp. 419–426 — [DOI:10.1109/ASRU46091.2019.9003788](https://doi.org/10.1109/ASRU46091.2019.9003788)

## Key takeaways

- Claimed: cross-sentence language modelling is well motivated for
  recurrent networks and for speech recognition, but the change to the
  training method it requires is rarely discussed, and the effect of how
  training sequences are constructed under different evaluation conditions
  is typically ignored.
- Claimed: the paper trains LSTM and Transformer language models on
  various kinds of training sequence and studies how robust each is to
  different evaluation modes.
- Claimed: on 300h Switchboard and Quaero English, models trained with
  back-propagation over sequences of concatenated sentences, with state
  carried over across sequences, outperform sentence-level training in
  perplexity and in word error rate for cross-utterance ASR.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

The paper asks a basic question about language-model training, which
sequences to train on given how the model will be evaluated, and answers
it for long-span, cross-sentence evaluation in speech recognition.

## Standing in the record

Registered as the origin of [SOTA-tmphph47](../practices.d/SOTA-tmphph47.md), which recommends carrying a
recurrent layer's state across segments in training if it will be carried
at inference, and holds this paper as its `introduced_by`. Schlag et al.
([LIT-tmpazhvc](LIT-tmpazhvc.md), §6.3) credit the principle, "make the training consistent
with the evaluation mode", to this paper (their reference Irie et al.,
2019b). It is not on arXiv; the identifier is the DOI. `Deferred` because
nobody has read it here, not on merit, and the abstract suggests it holds
a comparison of training regimes that the practice's source does not.

Access when seeded: the IEEE page is closed access. The abstract is from
the Semantic Scholar record of the DOI; Crossref gives the authors, venue
and pages, and only the month (December 2019), so `published:` is the
first of the month.
