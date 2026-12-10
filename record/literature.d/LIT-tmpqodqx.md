---
status: Active
title: 'Tying Word Vectors and Word Classifiers: A Loss Framework for Language Modeling'
version: 1
tags:
- model-architecture
- representation-and-encoding
- model-stability
- representation-learning
- tiny-models
date: '2026-12-09'
published: '2016-11-04'
arxiv: '1611.01462'
first_author: 'Inan'
keywords:
- 'weight-tying'
- 'reused-embeddings'
- 'augmented-loss'
- 'soft-targets'
- 'softmax-temperature'
- 'self-distillation'
- 'lstm-language-model'
- 'variational-dropout'
- 'penn-treebank'
- 'wikitext-2'
implementations: []
extends:
- LIT-680
summary: >-
  Inan, Khosravi and Socher (ICLR 2017), [ARXIV-1611.01462](https://arxiv.org/abs/1611.01462). Adds a KL term
  pulling the softmax towards a target built from the model's own
  embedding similarities, and derives that under this term alone, at high
  temperature and zero training loss, the output matrix spans the input
  embedding's space, which motivates tying. On 2-layer LSTMs (200, 650,
  1500 units), tying alone lowers PTB test perplexity 87.3 → 85.1, 77.7 →
  73.9 and 72.6 → 69.0, and WikiText-2 (33k vocabulary) 105.9 → 100.5 and
  95.3 → 87.7. The extra loss alone helps most at 200 units and least at
  1500. No run count or variance reported, no training perplexity,
  parameters not matched. The derivation explains why the tie costs nothing under
  the extra loss, not why it helps under plain cross-entropy.
---

<!-- inactive-ok-file: SOTA-tmpy5dh5, THEORY-105 — Proposed; cited as related work, its status noted where it bears -->
# LIT-tmpqodqx: Tying Word Vectors and Word Classifiers: A Loss Framework for Language Modeling

Inan, Khosravi (Stanford) and Socher (Salesforce Research), ICLR 2017,
[ARXIV-1611.01462](https://arxiv.org/abs/1611.01462), submitted 4 November 2016. Read here at v3 (11 March
2017). The paper says it builds on a Stanford CS224D course report from
spring 2016. Press and Wolf ([LIT-882](LIT-882.md)) reached the same tie
concurrently; neither paper compares itself with the other in an
experiment.

## Key takeaways

- **Two changes to a word-level LSTM language model** (§§3–4). The
  augmented loss (AL) adds α·KL(ỹ ‖ ŷ), where ŷ is the model's softmax at
  temperature τ and ỹ = softmax(Lᵀu/τ) scores every word by its inner
  product with the target word's embedding u. Reused embeddings (RE) set
  the output matrix W = Lᵀ and the output bias to zero. RE needs the
  embedding width to equal the hidden width
- **The derivation** (§4) assumes the embedding and hidden widths are
  equal, no output bias, the augmented loss alone, zero training loss and
  τ → ∞. Its gradient then matches the logits Wh to Lᵀu, so W's columns
  span the same space as Lᵀ's and W = LᵀA for some square A. A is
  absorbed into the network and W = Lᵀ is proposed, as "optimal in our
  setting of loss augmentation". The result is a column space, not an
  identity
- **The derivation's experiment** (§6.2, Figure 1, ten runs averaged): a
  2×300 LSTM on a 20,000-word PTB slice, no regularization, unit-norm
  embedding rows. The subspace distance between W and Lᵀ (0 identical,
  1 orthogonal) is "almost 1" with cross-entropy alone, which is what two
  unrelated subspaces of that size give, and about 0.06 with the
  augmented loss alone at τ = 10. It is already low at τ = 2. Perplexity
  is not measured in this experiment
- **PTB, test perplexity** (Table 1; baseline, AL, RE, both): 200 units
  87.3, 82.9, 85.1, 82.7; 650 units 77.7, 74.7, 73.9, 73.2; 1500 units
  72.6, 71.2, 69.0, 68.5. The tie alone gains 2.2, 3.8 and 3.6. The
  augmented loss alone gains 4.4, 3.0 and 1.4
- **WikiText-2, test perplexity** (Table 1, 33,278-word vocabulary): 200
  units 105.9, 103.8, 100.5, 98.9; 650 units 95.3, 93.1, 87.7, 87.0. The
  tie alone gains 5.4 and 7.6, more than on PTB at the same width. 1500
  units was not run for lack of compute
- **Half of WikiText-2, small model** (Table 2): each half is about PTB's
  size, which was meant to test whether AL's weaker WikiText-2 result
  came from the larger training set. Tie alone gains 6.1 and 7.7, the
  augmented loss 5.5 and 4.9. At PTB's data size the tie still beats the
  augmented loss, where on PTB at 200 units it did not (85.1 against 82.9)
- **The tie's gain does not shrink with width on PTB** (2.2, 3.8, 3.6 from
  200 to 1500 units), while the augmented loss's does. The conclusion's
  "reusing the word embedding ... is sufficient for large networks"
  rests on the 1500-unit row: both 68.5, tie alone 69.0
- **Against published models** (Table 3, PTB test): the tied 1500-unit
  LSTM with the augmented loss at 51M parameters, 68.5, against Gal's
  untied 66M variational LSTM at 73.4 and an ensemble of ten at 660M,
  68.7. The best row, a recurrent highway network with the tie at 24M and
  66.0, is attributed to Zilly et al. The same row appears in
  [LIT-882](LIT-882.md)

## Standing in the anthology

**Filed as the second controlled measurement of the tie, concurrent with
the first.** Press and Wolf ([LIT-882](LIT-882.md)) tied Zaremba et al.'s LSTMs
at their original hyperparameters. This paper ties its own variational
LSTMs at three widths and on two corpora, so it adds a middle width, a
second vocabulary (33k against PTB's 10k) and an augmented-loss arm
without the tie. Each comparison changes one thing in a fixed model and
is evidence, not adoption ([DP-005](../../docs/design-principles.md#dp-5)). It is the same scale as Press and Wolf:
recurrent, word-level, 66M parameters or fewer untied, no variance reported.
The two papers do not run each other's method. Press and Wolf have no
augmented loss, and this paper has no projection regularization and no
translation models. Read in full: [NOTE-tmpfdqfk](../notes.d/NOTE-tmpfdqfk.md).

**It extends distillation to a model teaching itself.** The augmented
loss is Hinton et al.'s soft-target term ([LIT-680](LIT-680.md)), which trains a
student on a teacher's softmax at a raised temperature. Here the target
is built from the model's own embeddings, not from a larger teacher.
§4's high-temperature step, that matching softmaxes at large τ matches
logits, is the one [LIT-680](LIT-680.md) makes, and the paper says it argues "in the
same way". Its gradient argument for why soft targets help (§3) is
[LIT-680](LIT-680.md)'s account, [THEORY-105](../theory.d/THEORY-105.md). It has no label-smoothing arm, so it
cannot separate the embedding-similarity ranking from softening the
target, the gap [THEORY-105](../theory.d/THEORY-105.md) names.

**What the abstract and the theory compress** ([DP-010](../../docs/design-principles.md#dp-10)). "Our framework
leads to tying" is a derivation whose conclusion is a shared column
space under the augmented loss alone at τ → ∞. The tied-only arm is
trained with plain cross-entropy, where the derivation says nothing. The
sentence most likely to travel is §6.2's "reusing the input embedding
matrix ... is not simply a kind of regularization, but is in fact an
optimal choice in our framework". No experiment tests it. The Figure 1
runs use no regularization and measure subspaces, not perplexity, and
training perplexity is never reported, so the signature Press and Wolf
read as regularization cannot be checked here. §6.3 explains the tie's
gains by its "explicit function to reduce the model size while
preserving the representational power", which is a capacity account.
"State of the art ... with a variety of network models": the paper's own
best LSTM ties an earlier recurrent highway network at 68.5, and the
best number in the table is attributed to another group.

**Two confounds in the small PTB rows.** Footnote 4: the 200-unit PTB
models were trained a second time from their own final weights, which
"did not change the final perplexity for baseline, but lead to
improvements for the other models". The augmented-loss weight was set
per dataset within a range (γ from 0.5 to 0.8 on PTB, 1.0 to 1.5 on
WikiText-2), and the baseline received no matching search.

**What it does not move.** It does not test a tied model against an
untied one of equal size: the tied model is always smaller, by 2M to
15M parameters on PTB by the record's arithmetic. It does not count
non-embedding parameters separately. Its two vocabularies come with two
corpora, so the larger tie gain on WikiText-2 is not a measurement of
vocabulary size.

**Its augmented loss is filed as [SOTA-tmpy5dh5](../practices.d/SOTA-tmpy5dh5.md)**, Proposed and unreplicated: the practice takes Table 1's two-by-two, where the term lowered tied test perplexity by 0.5 to 2.4, shrinking with width, and carries as conditions the baseline's missing γ search, footnote 4's second training session and the absent label-smoothing arm.
