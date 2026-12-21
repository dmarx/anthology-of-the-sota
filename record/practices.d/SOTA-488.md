---
number: 488
status: Proposed
formerly:
- SOTA-tmp1sh4j
promote_when: >-
  A second group adding the penalized projection to a tied language model
  trained without dropout, with λ swept, more than one seed per arm, and,
  in the same table, the same tied model regularized with dropout instead,
  tuned. The comparison that matters is against dropout, because that is
  what a practitioner would otherwise use. What would not count: another
  gain over an unregularized baseline, which is the comparison already in
  hand, or a projection used for some other purpose (to match an embedding
  width to a hidden width) without the penalty.
consensus: unreplicated
consensus_note: >-
  One group, one model size (two 200-unit LSTM layers, 2.69M parameters
  tied), one λ, four word-level corpora, one run per arm. The authors say
  it does not help their dropout-regularized large models and give no
  numbers. No later paper in the record uses or tests it.
title: 'In a small tied-embedding language model trained without dropout, insert an L2-penalized square projection before the output embedding'
version: 1
tags:
- model-stability
- tiny-models
- model-architecture
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-882 (Press and Wolf) is the only evidence: Tables 6 and 7, the
# small unregularized LSTM with and without the tie and the projection,
# in a two-by-two on four corpora.
- LIT-882
introduced_by:
# Proposed in the same paper, as a regularizer for the models it trained
# without dropout.
- LIT-882
extends:
- SOTA-469
implementations: []
summary: >-
  Press and Wolf (2016), [LIT-882](../literature.d/LIT-882.md). Insert a square matrix P between the top
  hidden state and the tied output embedding, h₃ = S P h₂, and add 0.15‖P‖²
  to the loss. On a small unregularized LSTM it took tied PTB test
  perplexity from 112.4 to 100.9, and lowered it on text8, IMDB and BBC
  too. Alone, without the tie, it did little and was worse on text8. One
  model size, one λ, single runs, and no comparison with dropout.
---
<!-- pattern-ok-file: retired-citations SOTA-469 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-488: In a small tied-embedding language model trained without dropout, insert an L2-penalized square projection before the output embedding

## What to do

If you tie the input and output embeddings in a small language model, as
[SOTA-469](SOTA-469.md) recommends, and train it without dropout:

1. Insert a learned H × H matrix P between the last hidden state and the
   tied matrix S, so the logits are S P h rather than S h.
2. Add λ‖P‖² to the loss. The only value tested is λ = 0.15.

The projection lets the shared matrix serve the output role through an
adaptation that is held near zero norm by the penalty, while the input
side reads S directly.

## Why

[LIT-882](../literature.d/LIT-882.md) ran the projection and the tie as a two-by-two on Zaremba et al.'s
small LSTM (two layers of 200 units, no dropout), at that model's
original hyperparameters. On Penn Treebank (Table 6), test perplexity was
114.5 for the baseline, 112.4 tied, 111.7 with the projection alone and
**100.9 with both**, at 2.69M parameters against the baseline's 4.65M.
Validation fell from 117.5 tied to 104.9 with both. The same small model
on three more corpora (Table 7, test) gave, for tied against tied with the
projection, 187.1 → 183.2 on text8, 94.8 → 91.5 on IMDB and 106.8 → 98.9 on
BBC. So the combination was the best arm on all four corpora, and the
gain on top of the tie was 3.3 to 11.5 points.

The projection alone is a different story: 111.7 against 114.5 on PTB,
but 199.0 against 195.3 on text8, 94.4 against 94.3 on IMDB and 108.7
against 110.8 on BBC. Its value is as a companion to the tie, which is
why this practice is stated for tied models only: it is an addition to
the tie of [SOTA-469](SOTA-469.md), whose small-model evidence it shares, and not an
alternative to it.

Training perplexity rose with the projection on PTB (36.4 → 53.5 for the
tied model) and BBC (30.1 → 45.7), while test perplexity fell, which is
the signature of a regularizer. The unregularized baseline overfits
badly (38.0 train against 114.5 test on PTB), and that is the regime the
evidence comes from.

## Conditions

- **Without dropout only.** [LIT-882](../literature.d/LIT-882.md) says the projection "does not help
  the large models, which employ dropout for regularization", and reports
  no numbers for it. Nothing compares the projection against dropout at
  the same model size, so this practice does not say it is a substitute
  for dropout, only that it helps where dropout is absent.
- **One model size and one λ.** Every arm is the 200-unit, two-layer
  LSTM, 4.65M parameters untied, with word-level vocabularies. λ = 0.15
  was fixed for every experiment and never swept.
- **An overfitting regime.** The evidence is multi-epoch training on
  small corpora where the baseline's training perplexity is a third of its
  test perplexity. Modern language-model pretraining also runs without
  dropout, but in a single pass over far more data, where the
  overfitting this addresses may not arise. Nothing in the record tests it
  there, or in a transformer.
- **Single runs, untuned baseline.** No seeds or variance. The
  hyperparameters are Zaremba et al.'s for the untied model, so neither
  the tied nor the projected arms were retuned. text8 reports no
  validation numbers.
- **It costs H² parameters and one H × H multiply per token**, 40K
  parameters at H = 200, small beside the matrix the tie removes.

## Source

Press and Wolf (2016), [LIT-882](../literature.d/LIT-882.md) — Tables 6 and 7, §3. Read as [NOTE-439](../notes.d/NOTE-439.md).

## Known implementations

-
