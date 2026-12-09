---
status: Active
title: 'Using the Output Embedding to Improve Language Models'
version: 1
tags:
- model-architecture
- representation-and-encoding
- representation-learning
- model-stability
- tiny-models
date: '2026-12-09'
published: '2016-08-20'
arxiv: '1608.05859'
first_author: 'Press'
keywords:
- 'weight-tying'
- 'tied-embeddings'
- 'output-embedding'
- 'projection-regularization'
- 'three-way-weight-tying'
- 'lstm-language-model'
- 'word2vec'
- 'neural-machine-translation'
- 'byte-pair-encoding'
implementations: []
compared_against:
- LIT-604
- LIT-603
summary: >-
  Press and Wolf (2016), [ARXIV-1608.05859](https://arxiv.org/abs/1608.05859). Set the input embedding equal to
  the output (softmax) matrix of a word-level LSTM language model. On Penn
  Treebank, against the Zaremba et al. models at their own hyperparameters,
  test perplexity falls from 78.4 to 74.3 for the 2×1500 dropout model
  (66M to 51M parameters) and from 114.5 to 112.4 for the unregularized
  2×200 model (4.65M to 2.65M). On a recurrent highway network it falls from
  68.5 to 66.0. Training perplexity rises in every dropout pair, so the gain
  reads as regularization. One run per arm, no variance, all models 66M
  parameters or fewer, vocabulary size never varied. The tie is harmful in
  word2vec skip-gram. In attention NMT, tying the decoder's two embeddings and
  the encoder's over a joint BPE vocabulary cuts parameters by about 52%, at
  test BLEU 33.46 against 33.13 (EN→FR) and 17.15 against 16.79 (EN→DE).
---

# LIT-tmpu262a: Using the Output Embedding to Improve Language Models

Press and Wolf (2016), Tel-Aviv University, [ARXIV-1608.05859](https://arxiv.org/abs/1608.05859), submitted
20 August 2016. Read here at v3 (21 February 2017), the EACL 2017 version.
Developed concurrently with Inan, Khosravi and Socher (arXiv 1611.01462),
who reached the same tie from a different argument ([LIT-tmpqodqx](LIT-tmpqodqx.md)).

## Key takeaways

- **The method** (§3): in a model whose input embedding U and output
  embedding V have the same shape, set U = V = S. In the LSTM models that
  means the embedding width equals the top LSTM's width, 200 or 1500. Tying
  removes one C × H matrix and changes nothing else, so compute per token
  is unchanged and the tied model is the smaller one
- **Why the tied matrix looks like an output embedding** (§3): under SGD the
  untied input embedding updates only the current input word's row, while
  the output embedding updates every row at every step. In the tied model
  every row except the input word's gets the output-embedding update, and
  the input word's row gets mostly the input-embedding update, because the
  output term scales with the probability of the same word appearing twice
  in a row. That probability is asserted to be small and "verified
  experimentally", with no number
- **Measured, the tied matrix is closer to the output embedding** (Table 4):
  Spearman correlation of all pairwise cosine distances. In the small NNLM,
  input–output 0.13, input–tied 0.31, output–tied 0.65. In the large one,
  0.16, 0.45 and 0.77. In word2vec the order reverses: input–output 0.77,
  output–tied 0.39
- **In an LSTM LM the output embedding is the better word embedding**
  (Table 3, small model only): on five word-similarity benchmarks the input
  embedding is far behind (Simlex-999 on PTB 0.02 against 0.13 output and
  0.14 tied), and the tied embedding is about equal to the output one. In
  word2vec skip-gram on text8 (Table 2) the input embedding is slightly the
  better and the tied embedding is clearly worse (Simlex 0.30, 0.29, 0.17)
- **PTB, with dropout** (Table 5, Zaremba et al.'s large model, two 1500-unit
  LSTM layers, dropout 0.65): test 78.4 → 74.3, validation 82.2 → 77.7,
  66M → 51M parameters. With Bayesian dropout and weight decay, 75.2 → 73.2.
  On a recurrent highway network with Bayesian dropout, 68.5 → 66.0 and 32M
  → 24M, which was the state of the art the paper claims. Training
  perplexity rises with the tie in all three pairs (37.8 → 48.5, 24.3 → 28.2,
  67.4 → 74.1)
- **PTB, no dropout** (Table 6, Zaremba et al.'s small model, two 200-unit
  layers): test 114.5 → 112.4 with the tie alone. Projection regularization
  (a matrix P before the output embedding, penalty 0.15‖P‖², λ fixed and
  never swept) alone gives 111.7. Both together give 100.9, and 104.9 on
  validation against 120.7. The combination gains far more than the sum of
  its parts. The paper says PR "does not help the large models", with no
  numbers
- **Three more datasets, small model only** (Table 7, test perplexity,
  baseline → tied → PR → both): text8 195.3 → 187.1 → 199.0 → 183.2; IMDB
  94.3 → 94.8 → 94.4 → 91.5; BBC 110.8 → 106.8 → 108.7 → 98.9. **On IMDB the
  tie alone is worse.** text8 reports no validation numbers
- **NMT** (Table 8, DL4MT attention models, hidden 1000, embeddings 500,
  Adadelta, 300K updates, BPE with 89,500 merges learned on the union of
  both languages): tying the decoder's input and output embeddings cuts
  about 28% of parameters (168M → 122M EN→FR, 165M → 119M EN→DE). Test BLEU
  33.13 → 33.26 and 16.79 → 16.54. **Three-way weight tying** (TWWT), which
  also ties the encoder's input embedding over one joint vocabulary, gives
  80M and 79M, about 52% fewer than baseline, at 33.46 and 17.15. Table 1
  motivates it: 85K of 94K subwords are shared between English and French,
  80K of 94K between English and German

## Standing in the anthology

**Filed as the record's controlled evidence for tying input and output
embeddings, at the scale where it was measured.** Every comparison holds
the architecture, data and hyperparameters fixed and changes only the tie,
which is more than the model reports in the record that adopt it do
([DP-005](../../docs/design-principles.md#dp-5)). It is also small: the largest language model is 66M parameters,
all of them recurrent and word-level, on PTB, text8, BBC and IMDB, and
each arm is one run with no variance reported. The hyperparameters are
Zaremba et al.'s, tuned for the untied model, which if anything
handicaps the tied one. Parameters are not matched. The tied model is
always smaller and the comparison is at equal compute and equal tokens.
Embedding parameters are counted in every size the paper reports, and the
tie is what moves them: by the difference in Table 6, the small PTB model's
softmax matrix is 2.0M of its 4.65M parameters, 43% of the model. Read in full: [NOTE-tmpg1oqz](../notes.d/NOTE-tmpg1oqz.md).

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "A significant reduction in
perplexity" is not tested for significance and rests on single runs. The
"variety of neural network language models" is three LSTM-family models on
PTB, and on the other three datasets only the small unregularized one,
where the tie alone is worse on IMDB. The large gains in Tables 6 and 7
come from the tie and projection regularization together, which is the
paper's second method, not its first. "Without harming their performance"
in translation is one run per arm, and decoder tying on EN→DE loses 0.25
test BLEU. "Less than half" holds only for three-way tying, which needs a
joint subword vocabulary with most of its entries shared.

**It compares the tie against word2vec's choice not to tie.** The
skip-gram model of Mikolov et al. ([LIT-604](LIT-604.md), [LIT-603](LIT-603.md)) keeps separate input
and output vectors and returns the input ones. Training it tied on text8
cuts every word-similarity score (Table 2), confirming Goldberg and Levy's
argument that skip-gram needs two matrices, while the LSTM language model
benefits from one. The paper's account of the difference is that the LSTM
layers decouple the two roles. That is an argument, not a measurement.

**It does not choose a vocabulary size.** Every language-model comparison
uses the dataset's standard vocabulary (Mikolov et al.'s for PTB and text8,
Miyamoto and Cho's for BBC and IMDB), and the paper never varies it. The
NMT runs use one BPE setting.
