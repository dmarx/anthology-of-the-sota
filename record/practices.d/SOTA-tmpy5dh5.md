---
status: Proposed
promote_when: >-
  A second group adding the embedding-similarity soft target to a tied
  language model, with the loss weight and temperature tuned for every
  arm (the baseline included), more than one seed per arm, and a
  label-smoothing arm at matched target entropy in the same table, at two
  widths or more. What would not count: a gain over a baseline whose
  regularization was not retuned, or a gain that a label-smoothing arm
  matches, which would make it generic output-confidence regularization
  rather than this term.
consensus: unreplicated
consensus_note: >-
  One group (Inan, Khosravi and Socher), word-level LSTMs at three widths
  on two corpora, one run per arm. The tie it was derived alongside was
  adopted widely; the loss term itself does not appear elsewhere in the
  record, tested or adopted.
title: "In a small word-level language model, add a soft-target term pulling the output toward the softmax of the target word's embedding similarities"
version: 1
tags:
- training-optimization
- tiny-models
- model-stability
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-tmpqodqx's Tables 1 and 2: the augmented loss crossed with the tie
# on variational-dropout LSTMs at 200, 650 and 1500 units, PTB and
# WikiText-2. It is the only evidence.
- LIT-tmpqodqx
introduced_by:
# Proposed in the same paper, as a self-distillation term in the manner
# of LIT-680's soft targets with the model's own embeddings as teacher.
- LIT-tmpqodqx
extends:
- SOTA-469
implementations: []
summary: >-
  Inan, Khosravi and Socher (2017), [LIT-tmpqodqx](../literature.d/LIT-tmpqodqx.md). Add α·KL(ỹ ‖ ŷ) to the
  cross-entropy, where ỹ = softmax(Lᵀu/τ) scores every word by its inner
  product with the target word's embedding u and ŷ is the model's softmax
  at temperature τ. On a tied LSTM it lowered PTB test perplexity by 2.4,
  0.7 and 0.5 at 200, 650 and 1500 units, and WikiText-2's by 1.6 and 0.7.
  Untied, it gained 4.4, 3.0 and 1.4 on PTB. Single runs, the loss weight
  searched for these arms only, no label-smoothing control.
---
<!-- inactive-ok-file: SOTA-469, THEORY-105 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpy5dh5: In a small word-level language model, add a soft-target term pulling the output toward the softmax of the target word's embedding similarities

## What to do

In a small language model, alongside the tie of [SOTA-469](SOTA-469.md):

1. For each position, take the target word's embedding u (its row of the
   input embedding L) and form ỹ = softmax(Lᵀu / τ), a distribution over
   the vocabulary that favours words whose embeddings are close to u.
2. Add α·KL(ỹ ‖ ŷ) to the cross-entropy, where ŷ is the model's own
   softmax at the same temperature τ.

The paper uses τ = 20 and α = γτ, with γ between 0.5 and 0.8 on PTB and
between 1.0 and 1.5 on WikiText-2, set per dataset. It does not say how γ
was chosen within those ranges or whether gradients flow into L through
ỹ.

This is distillation's soft-target term ([LIT-680](../literature.d/LIT-680.md)) with the model's own
embedding table in the teacher's place: every training example also
teaches the model that words near the target were nearly right.

## Why

[LIT-tmpqodqx](../literature.d/LIT-tmpqodqx.md) crossed the term with the tie on two-layer variational-dropout
LSTMs, embedding width equal to hidden width, and changed nothing else
between the four arms of each row. Test perplexity (Table 1):

| Corpus | Width | Baseline | + soft target | Tied | Tied + soft target |
|---|---|---|---|---|---|
| PTB | 200 | 87.3 | 82.9 | 85.1 | 82.7 |
| PTB | 650 | 77.7 | 74.7 | 73.9 | 73.2 |
| PTB | 1500 | 72.6 | 71.2 | 69.0 | 68.5 |
| WikiText-2 | 200 | 105.9 | 103.8 | 100.5 | 98.9 |
| WikiText-2 | 650 | 95.3 | 93.1 | 87.7 | 87.0 |

On each half of WikiText-2 at 200 units (Table 2, about PTB's training
size), the term lowered tied test perplexity from 141.9 to 140.6 and from
140.9 to 138.4.

So the term helped in every pair, tied or not, and it helped most in the
narrowest model. On top of the tie, which is how this practice states it,
the gain was 2.4, 0.7 and 0.5 on PTB from 200 to 1500 units, 1.6 and 0.7 on
WikiText-2, and 1.3 and 2.5 on the halves. Without the tie it was larger,
4.4, 3.0 and 1.4 on PTB, which is consistent with the two changes working
partly through one mechanism, as the paper's derivation argues: under
this term alone, at high temperature, the output matrix comes to span the
input embedding's space.

## Conditions

- **The gain shrinks with width.** 2.4 points at 200 units on PTB, 0.5
  at 1500. The paper's own conclusion is that for large networks the tie
  alone gets most of the gain. Every model is 66M parameters or fewer,
  recurrent and word-level, with 10k and 33k vocabularies. Nothing tests
  it in a transformer or with subwords.
- **The baseline had no matching search.** γ was set per dataset from a
  range for the arms with the term and not for the others, so part of
  each gain may be the search.
- **The 200-unit PTB rows include a second training session.** Footnote
  4: those models were trained again from their own final weights, which
  did not change the baseline and improved the others. The largest
  on-top-of-the-tie gain, 2.4, is from those rows.
- **Not "for little data".** The paper explains the term's smaller gain
  on WikiText-2 by its larger training set. Its own Table 2 contradicts
  that: at PTB's training size, the untied term still loses to the tie
  alone (142.5 against 141.9, 143.7 against 140.9), where on PTB at the same
  width it won. Vocabulary size is the untested remaining difference, so
  this practice is stated by model size, not data size.
- **No label-smoothing control.** Any soft target lowers the model's
  confidence. Without an arm that softens the target uniformly to the
  same entropy, the evidence cannot show that the similarity ranking over
  wrong words is what helps, the gap [THEORY-105](../theory.d/THEORY-105.md) records for soft targets
  in general.
- **Single runs.** No seeds or variance anywhere in Tables 1 and 2, so
  the 0.5–0.7 gains at 650 and 1500 units are not separable from noise.

## Source

Inan, Khosravi and Socher (2017), [LIT-tmpqodqx](../literature.d/LIT-tmpqodqx.md) — §3, Tables 1 and 2,
footnote 4, Appendix A. Read as [NOTE-tmpfdqfk](../notes.d/NOTE-tmpfdqfk.md).

## Known implementations

-
