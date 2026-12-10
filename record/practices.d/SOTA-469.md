---
number: 469
status: Proposed
formerly:
- SOTA-tmpcglct
promote_when: >-
  A decoder-only language model of 1B parameters or more trained tied and
  untied at the same non-embedding size and the same tokens, with more than
  one seed per arm, scored on loss and on named benchmarks, and reported
  with both the all-in and the non-embedding parameter counts. A model
  report that ties and compares itself with an untied model from another
  lab does not count, and neither does an encoder, whose output embedding
  is thrown away after pre-training.
title: 'Tie the output projection to the input embedding in a small language model'
version: 1
tags:
- model-architecture
- tiny-models
- representation-and-encoding
date: '2026-12-09'
source:
# LIT-882 and LIT-tmpqodqx are the two original controlled
# comparisons, concurrent, both word-level LSTMs.
# LIT-876 repeats it on a transformer decoder at 125M and 350M, and
# is the only arm that spends the saving. LIT-711's Table 1 has the one
# equal-parameter comparison, inside the decoder of an encoder-decoder.
- LIT-882
- LIT-tmpqodqx
- LIT-876
- LIT-711
introduced_by:
# Introduced concurrently: Press and Wolf (arXiv v1 2016-08-20) and Inan,
# Khosravi and Socher (arXiv v1 2016-11-04), from different arguments.
- LIT-882
- LIT-tmpqodqx
implementations: []
consensus: emerging
consensus_note: >-
  Four groups, three architectures, all at 350M parameters or fewer, every
  arm a single run. They agree in direction: tying costs between nothing
  and 0.6 benchmark points, and saves 12–25% of a small model's parameters.
  Shipped models split (Gemma ties, LLaMA-2 does not), which is not
  evidence either way (DP-005). The record holds no tied-against-untied
  comparison in a decoder above 350M.
summary: >-
  Press and Wolf (2016), [LIT-882](../literature.d/LIT-882.md): set the softmax weight matrix equal
  to the input embedding. In word-level LSTM language models it lowered
  test perplexity in six of seven pairs with fewer parameters. MobileLLM
  ([LIT-876](../literature.d/LIT-876.md)) found it cost 0.2 points at 125M and 0.6 at 350M while
  saving 16M and 29M parameters, and gained 0.2 once the saving bought two
  more layers. Single runs throughout.
extended_by:
- SOTA-tmp1sh4j
- SOTA-tmpn11k8
- SOTA-tmpy5dh5
---

<!-- inactive-ok-file: SOTA-293, SOTA-tmp1sh4j, SOTA-tmpl3dhv, SOTA-tmpn11k8, SOTA-tmpy5dh5 — Proposed; cited as related work, its status noted where it bears -->
# SOTA-469: Tie the output projection to the input embedding in a small language model

## Source

- Press and Wolf (2016), [LIT-882](../literature.d/LIT-882.md) — Tables 2, 5 and 6. Read as
  [NOTE-439](../notes.d/NOTE-439.md).
- Liu et al. (2024), [LIT-876](../literature.d/LIT-876.md) — MobileLLM, §2.2.3, Table 1 and
  Table 10. Read as [NOTE-441](../notes.d/NOTE-441.md).
- Narang et al. (2021), [LIT-711](../literature.d/LIT-711.md) — Table 1, the embedding-sharing rows.

## The practice

**Use one vocabulary matrix for both ends of the network.** The input
lookup reads row *i* of a V × d matrix for token *i*, and the output
projection multiplies the final hidden state by the same matrix,
transposed, to produce the logits. The untied model has two such
matrices. Tying removes one of them. Inan et al. drop the output bias along
with the separate matrix, setting W = Lᵀ and b = 0 ([LIT-tmpqodqx](../literature.d/LIT-tmpqodqx.md), §4). No
paper in the record measures the bias on its own.

**The reason is the parameter budget, and it is large only when the model
is small.** A V × d matrix does not grow with depth, so its share of the
model falls as the model grows. MobileLLM puts the embeddings at over 20%
of a 125M model and at 3.7% of LLaMA-7B. At 2B, untying Gemma would add
525M parameters to 2.51B, about 21% ([NOTE-447](../notes.d/NOTE-447.md)). At that share the
saving is worth having, and the evidence below says it costs little.

## The evidence

**Press and Wolf, and concurrently Inan et al., measured it on recurrent
language models.**
[LIT-882](../literature.d/LIT-882.md) tied the input embedding to the softmax matrix of the
Zaremba et al. LSTMs on Penn Treebank, at the original hyperparameters.

| Model | Untied test perplexity | Tied test perplexity | Parameters |
|---|---|---|---|
| Small, no dropout | 114.5 | 112.4 | 4.65M → 2.65M |
| Large, dropout | 78.4 | 74.3 | 66M → 51M |
| Large, Bayesian dropout and weight decay | 75.2 | 73.2 | 66M → 51M |
| Recurrent highway network¹ | 68.5 | 66.0 | 32M → 24M |

Six of seven pairs lowered test perplexity. Training perplexity rose in
every dropout pair, which is why the paper reads the gain as
regularization. In attention NMT, tying the decoder's two embeddings to
the encoder's over a joint BPE vocabulary cut parameters by about 52% at
equal or better BLEU. The same tie is harmful in word2vec skip-gram, where
the two matrices have different jobs.

¹ Inan et al. print the same tied highway-network row and attribute it to
Zilly et al., "developed following our work". Neither paper describes
training it.

**Inan et al. ran the tie as one arm of a two-by-two design.**
[LIT-tmpqodqx](../literature.d/LIT-tmpqodqx.md) crosses the tie with an augmented loss of its own (below) on
variational-dropout LSTMs, embedding width equal to hidden width, and adds
WikiText-2, a corpus with a 33k vocabulary against PTB's 10k. Test
perplexity, untied against tied, without the augmented loss (Table 1):

| Corpus | Width | Untied | Tied |
|---|---|---|---|
| PTB | 200 | 87.3 | 85.1 |
| PTB | 650 | 77.7 | 73.9 |
| PTB | 1500 (66M → 51M) | 72.6 | 69.0 |
| WikiText-2 | 200 | 105.9 | 100.5 |
| WikiText-2 | 650 | 95.3 | 87.7 |

On halves of WikiText-2, each about PTB's training size, the tie gained
6.1 and 7.7 (Table 2), against 2.2 on PTB. Single runs, no training
perplexity, and the 200-unit PTB arms other than the baseline were
retrained from their own final weights (footnote 4). Both papers are 66M
parameters or fewer, word-level and one run per arm.

**MobileLLM repeated it on a transformer decoder.** [LIT-876](../literature.d/LIT-876.md)'s Table 1
ablates the tie on a 30-layer, d = 512 model with a 32k vocabulary,
trained for 0.25T tokens and scored on an eight-task zero-shot average:

| Arm | Parameters | Average |
|---|---|---|
| Untied | 135M | 44.8 |
| Tied | 119M | 44.6 |
| Tied, two more layers | 125M | 45.0 |

At 350M the tie cost 0.6 points (49.8 against 49.2) and saved 28.7M, with
no arm that spent the saving. Neighbouring rows elsewhere in the paper move
by 0.5, so both gaps are inside the noise of a single run. What the table
does show is that a 16M saving spent on depth recovered the loss and more.

**Narang et al. is the one comparison at equal parameters.** The T5
baseline in [LIT-711](../literature.d/LIT-711.md) ties three matrices: the encoder's input, the
decoder's input and the decoder's output. Its Table 1 untied them in
pairs, at 223M parameters:

| Arm | Parameters | Final pre-training loss | SuperGLUE |
|---|---|---|---|
| All three tied (baseline) | 223M | 1.838 | 71.66 |
| Decoder input tied to output, encoder separate | 248M | 1.827 | 74.86 |
| Encoder and decoder inputs tied, decoder output separate | 248M | 1.840 | 71.70 |
| All three untied | 273M | 1.834 | 72.99 |

The two 248M rows hold the parameter count fixed and differ only in which
matrix the decoder's output shares. Sharing it with the decoder's own
input was the best arm in the table; separating it was no better than the
smaller baseline. The paper's own summary, and [LIT-711](../literature.d/LIT-711.md)'s, says untying
helped. What helped was untying the encoder from the decoder. The ± the
paper reports on early loss is 0.002–0.007.

## Conditions

- **Small models, where the matrix is a large share.** Every comparison is
  at 350M or below. Above that, nothing in the record measures the tie,
  and the parameter argument weakens as the share falls.
- **Count the saving honestly.** A tied model is smaller all-in. Compare it
  with an untied model at the same non-embedding size, or spend the saving
  and say where it went, as MobileLLM's third row does. [SOTA-293](SOTA-293.md) asks for
  the all-in count; this practice needs both.
- **Not for encoders pre-trained for transfer.** Chung et al.
  ([LIT-870](../literature.d/LIT-870.md)) find the opposite trade in a 177M multilingual encoder:
  untying at equal width raised a six-task average from 62.3 to 62.7,
  mixed across tasks, at 92M more pre-training parameters. An encoder
  discards its output embedding after pre-training, so the matrix it
  unties costs nothing at fine-tuning time. That is a different budget
  from a decoder, which keeps both ends. [LIT-681](../literature.d/LIT-681.md) found untied embeddings
  did not help a one-day BERT either.
- **No study varies the vocabulary within one corpus.** PTB's 10k,
  WikiText-2's 33k, MobileLLM's 32k, T5's 32k. Inan et al.'s tie gains
  more on WikiText-2 than on PTB, including at PTB's training-set size,
  which is consistent with the case growing with V, as the parameter
  argument implies, but confounded with the corpus.
- **Retune regularization when you tie.** In Press and Wolf's dropout
  pairs, training perplexity rose in every pair while test perplexity fell
  ([LIT-882](../literature.d/LIT-882.md), Table 5: the large LSTM went from 37.8 to 48.5 train and from
  78.4 to 74.3 test). So the tie competes with dropout and weight decay
  rather than stacking freely, and settings tuned for the untied model are
  not tuned for the tied one. The exception is the unregularized small
  model, where the tie alone lowered training perplexity too (38.0 to 36.4,
  Table 6).
- **Not in a shallow embedding model.** In word2vec skip-gram the two
  matrices score co-occurrence directly, with no layers between them, and
  tying lowered every word-similarity score there ([LIT-882](../literature.d/LIT-882.md), Table 2:
  Simlex-999 0.30 for the input embedding against 0.17 tied, one model on
  text8). The tie needs layers between the input and output roles.

## What this does not say

It does not say tied embeddings learn better representations. Press and
Wolf compare the matrices on word-similarity benchmarks and find the tied
one closer to the untied output embedding than to the input one, and
Chung et al. find the untied output embedding worse at lexical similarity.
Neither result is a claim about the model's quality.

It does not say why the tie works. Press and Wolf read it as
regularization, from training perplexity that rises while test perplexity
falls. Inan et al. derive the tie from an augmented loss, a KL term
pulling the output distribution toward softmax(Lᵀu/τ) over the target
word's embedding u, which extends distillation's soft targets ([LIT-680](../literature.d/LIT-680.md))
with the model's own embedding table as teacher. In the high-temperature
limit, and only under that loss, the output matrix's column space equals
the embedding's (W = LᵀA), and they argue the tie is "not simply a kind of
regularization". That claim is untested: they report no training
perplexity, and their tied-only arm is trained on plain cross-entropy.
The two accounts are compatible, and no experiment separates them.

It also does not say
that large models should untie: the record has no measurement there in
either direction.

Three practices build on the tie and are filed separately, each at its own strength: [SOTA-tmpn11k8](SOTA-tmpn11k8.md) extends it to the encoder's input in a translation model with a joint vocabulary (no BLEU lost at about half the parameters, in two groups' runs), [SOTA-tmp1sh4j](SOTA-tmp1sh4j.md) adds Press and Wolf's penalized projection for a tied model trained without dropout, and [SOTA-tmpy5dh5](SOTA-tmpy5dh5.md) adds Inan et al.'s embedding-similarity soft target on top of the tie, whose gain shrank from 2.4 to 0.5 perplexity as the LSTM widened.

For the encoder case this practice excludes, [SOTA-tmpl3dhv](SOTA-tmpl3dhv.md) files [LIT-870](../literature.d/LIT-870.md)'s opposite recommendation: untie, narrow only the input table, and spend the saving on depth.

## Known implementations

- Gemma 1–3 ([LIT-871](../literature.d/LIT-871.md), [LIT-883](../literature.d/LIT-883.md), [LIT-868](../literature.d/LIT-868.md)) tie.
- MobileLLM ([LIT-876](../literature.d/LIT-876.md)) ties.
