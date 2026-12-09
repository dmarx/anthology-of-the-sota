---
status: Read
paper: LIT-tmpu262a
title: 'Using the Output Embedding to Improve Language Models'
version: 1
date: '2026-12-09'
summary: >-
  Tie the input embedding to the softmax matrix. Word-level LSTM language
  models up to 66M parameters, at the untied baseline's hyperparameters, one
  run per arm: PTB test perplexity 78.4 → 74.3 (66M → 51M) with dropout and
  114.5 → 112.4 (4.65M → 2.65M) without. Training perplexity rises in the
  dropout pairs, so there the gain behaves as regularization. The tied matrix resembles the untied
  output embedding (rank correlation 0.65–0.77), not the input one. Harmful
  in word2vec. Vocabulary size is never varied.
---

<!-- inactive-ok-file: SOTA-125, SOTA-293, SOTA-326, SOTA-378, THEORY-090 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-tmpg1oqz: Using the Output Embedding to Improve Language Models

Read in full from the arXiv v3 PDF (21 February 2017) as extracted text: the
seven-page PDF's body, eight tables and the references. The paper has no figures
and no appendix. v3 is the latest arXiv version and corresponds to the EACL
2017 paper; v1 (20 August 2016) was not compared. Table 7 was extracted with
its columns intact but its row labels displaced, and was read against the
caption and the prose. Table 8's single test column for EN→DE does not say
whether it is newstest2014 or newstest2015, though §4.3 names both.

## Contribution

The first controlled measurement of tying a language model's input
embedding to its output embedding. Tying had been used earlier, in Mnih
and Hinton's log-bilinear model, without being explained or tested. The
paper shows, by update rules and by measurement, that a word-level LSTM's
softmax matrix is the better of its two word embeddings, and that setting
the input embedding equal to it lowers perplexity at fewer parameters. It
adds projection regularization for models without dropout, and a
three-way tie for translation models with a joint subword vocabulary.

## Key insight

**The output embedding is trained on every row at every step, and the
input embedding is not.** An untied input embedding updates one row per
step, the current word's, so rare words are rarely updated. The softmax
gradient touches every row. Tie them, and every row except the input
word's receives the output-embedding update. The shared matrix therefore
grows up as an output embedding that the input side reuses, which is what
Table 4 measures. Whether the perplexity gain comes from that or simply
from having fewer parameters to overfit with, the paper does not separate:
training perplexity rises with the tie in every dropout pair, and the
paper itself reads that as "less overfitting, as expected due to the
reduction in the number of parameters" (§4.2).

## Assumptions

- The input and output embeddings have the same shape, C × H. In the LSTM
  models the embedding width equals the top LSTM layer's width, 200 or
  1500. A model whose embedding and hidden widths differ needs a projection,
  which the paper does not test as a means of tying
- Word-level vocabularies: PTB and text8 with Mikolov et al.'s
  vocabularies, BBC and IMDB with Miyamoto and Cho's. Sizes are not stated.
  The parameter differences imply about 10,000 words for PTB (2.0M / 200
  and 15M / 1500)
- Two LSTM layers. Small: 200 units, no regularization, 4.65M parameters.
  Large: 1500 units, three dropout layers at 0.65, 66M. Weight
  initialization, learning-rate schedule and batch size all taken from
  Zaremba et al. for both arms (§4.2), so hyperparameters are the untied
  baseline's
- The update-rule analysis (§3) assumes plain SGD and that the input word
  is never the target (i_t ≠ o_t). It is an argument about the structure
  of the gradient, not a theorem with a stated conclusion
- One run per arm everywhere. No seeds, variance or significance tests
- Equal compute and equal training tokens within each pair. Parameters
  are not matched: the tied model is always the smaller one

## Key results

- **Embedding quality, word2vec** (Table 2, skip-gram on text8, words
  appearing at least five times): input, output, tied. Simlex-999 0.30,
  0.29, 0.17; Verb-143 0.41, 0.34, 0.12; MEN 0.66, 0.61, 0.50; Rare-Word
  0.34, 0.34, 0.23; MTurk-771 0.59, 0.54, 0.37. The skip-gram objective
  used is not stated
- **Embedding quality, small NNLM** (Table 3, Spearman ρ): on PTB, input,
  output, tied: Simlex 0.02, 0.13, 0.14; Verb-143 0.12, 0.37, 0.32; MEN
  0.11, 0.21, 0.26; Rare-Word 0.28, 0.38, 0.36; MTurk 0.17, 0.28, 0.30. On
  text8 the same ordering (Simlex 0.17, 0.27, 0.28). No large-model row
- **Similarity of the matrices** (Table 4, rank correlation of all pairwise
  cosine distances): word2vec In–Out 0.77, In–Tied 0.19, Out–Tied 0.39.
  Small NNLM 0.13, 0.31, 0.65. Large NNLM 0.16, 0.45, 0.77
- **PTB with dropout** (Table 5, word-level perplexity, train / validation
  / test): large 37.8 / 82.2 / 78.4 at 66M, tied 48.5 / 77.7 / 74.3 at
  51M. With Bayesian dropout and weight decay 24.3 / 78.1 / 75.2, tied
  28.2 / 75.8 / 73.2. RHN with Bayesian dropout 67.4 / 71.2 / 68.5 at 32M,
  tied 74.1 / 68.1 / 66.0 at 24M. "With and without weight decay ...
  similar results" is stated without a table
- **PTB without dropout** (Table 6): small 38.0 / 120.7 / 114.5 at 4.65M;
  + tie 36.4 / 117.5 / 112.4 at 2.65M; + projection regularization 50.8 /
  116.0 / 111.7 at 4.69M; + both 53.5 / 104.9 / 100.9 at 2.69M
- **Other corpora, small model** (Table 7, test; validation where given):
  text8 195.3, 187.1, 199.0, 183.2 for baseline, tie, PR, both, with no
  validation numbers. IMDB 94.3, 94.8, 94.4, 91.5 (validation 94.1, 94.6,
  94.0, 91.2). BBC 110.8, 106.8, 108.7, 98.9 (validation 103.6, 99.4, 104.9,
  96.4)
- **NMT** (Table 8, BLEU validation / test): EN→FR baseline 168M 29.49 /
  33.13, decoder tie 122M 29.47 / 33.26, three-way tie 80M 29.43 / 33.46.
  EN→DE baseline 165M 20.96 / 16.79, decoder tie 119M 21.09 / 16.54,
  three-way 79M 21.02 / 17.15. Shared subwords (Table 1): 85K of 94K for
  EN→FR, 80K of 94K for EN→DE

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Tying input and output embeddings lowers perplexity in word-level LSTM language models | moderate | Tables 5–7: seven pairs that change only the tie, four on PTB at 4.65M–66M and three on other corpora at 4.65M, one run each. Lower test perplexity in six; reversed on IMDB (94.3 → 94.8) |
| C2 | The gain comes with fewer parameters at equal compute | strong | Tables 5, 6, 8: the parameter counts follow by construction, and nothing else in the model changes |
| C3 | The gain is a regularization effect | moderate | Table 5: training perplexity rises in all three dropout pairs while validation falls. Table 6 is the exception: the tie alone lowers training perplexity in the unregularized small model (38.0 → 36.4). The paper's own reading (§4.2), not separately tested |
| C4 | The tied matrix evolves like the untied output embedding, not the input one | moderate | §3 gradient argument, and Table 4: Out–Tied 0.65 and 0.77 against In–Tied 0.31 and 0.45. The supporting premise that p(i_t) is small is "verified experimentally" with no number |
| C5 | In an LSTM LM the output embedding is a better word embedding than the input embedding | moderate | Table 3: small model only, five similarity benchmarks, PTB and text8 |
| C6 | Tying is harmful in word2vec skip-gram | moderate | Table 2: one model on text8, every benchmark lower |
| C7 | Projection regularization improves unregularized models, and works best with the tie | weak | Tables 6, 7: small model only, λ = 0.15 never varied. Alone it is worse on text8 (199.0 against 195.3). "Does not help the large models" is given without numbers |
| C8 | Tying halves an NMT model's size without harming translation | weak | Table 8: one run per arm. Decoder tying loses 0.25 test BLEU on EN→DE. The halving needs three-way tying and a joint BPE vocabulary |
| C9 | The LSTM layers decouple the input and output roles, which is why tying works there and not in word2vec | unsupported | §3, an argument. Nothing varies the depth between the two embeddings |

## Method

In a language model with input embedding U (C × H) and output embedding V
(C × H), the logits are h₃ = V h₂, where h₂ is the top LSTM layer's output
and the input word i_t enters as U's row. Weight tying sets U = V = S and
trains S with the sum of both gradients (§3).

Projection regularization (§3), for models without dropout: insert
P ∈ ℝ^{H×H} so that h₃ = V P h₂, and add λ‖P‖² to the loss with
λ = 0.15. P gives the shared matrix a regularized adaptation between its
two roles.

Three-way weight tying (§3), for a translation model with a joint BPE
vocabulary: the encoder's input embedding, the decoder's input embedding
and the decoder's output embedding are one matrix over the union of the
source and target subwords.

## Concepts

- **Input embedding** — U, the matrix that maps the current token to a
  vector. The one word2vec returns
- **Output embedding** — V, the matrix whose rows score each vocabulary
  item against the top hidden state. Later work calls it the unembedding
- **Weight tying (WT)** — U = V. The paper's name for what later work calls
  tied embeddings
- **Projection regularization (PR)** — an extra H × H matrix before the
  output embedding, under an L2 penalty
- **Three-way weight tying (TWWT)** — the encoder input, decoder input and
  decoder output embeddings of a translation model, all one matrix

## Connections

The language models are Zaremba et al.'s small and large LSTMs, and the
dropout variant is Gal's Bayesian dropout; the strongest model is a
recurrent highway network (Zilly et al.). None of these is in the record.
The word2vec experiments test skip-gram ([LIT-604](../literature.d/LIT-604.md), [LIT-603](../literature.d/LIT-603.md)) tied against its
usual untied form, and confirm Goldberg and Levy's argument that its two
matrices must differ. The NMT experiments segment with joint BPE as in
Sennrich et al. ([LIT-003](../literature.d/LIT-003.md)). Inan, Khosravi and Socher reached the same tie
concurrently, from a loss framework built on distillation's soft targets
([LIT-680](../literature.d/LIT-680.md)). Their paper is [LIT-tmpqodqx](../literature.d/LIT-tmpqodqx.md). The tie was then adopted
broadly, and three adopters in the record state it without measuring it:
Gemma ([LIT-tmpdxc9g](../literature.d/LIT-tmpdxc9g.md)), Falcon-H1-Tiny ([LIT-119](../literature.d/LIT-119.md)), and the T5 baseline of
Narang et al. ([LIT-711](../literature.d/LIT-711.md)), which ties and then tests untying.

## Recommendations

- **R1** — In a small language model, tie the input embedding to the output
  embedding. It removes a C × H matrix at no compute cost and did not
  raise test perplexity in six of seven controlled pairs. *Topic:*
  model-architecture, tiny-models. *Status:* standard at the scale tested.
  *Strength:* moderate (C1, C2), at 66M parameters and below, recurrent,
  word-level. *Applies when:* the embedding width equals the width of the
  layer before the softmax
- **R2** — Treat the tie as a regularizer when tuning: it raises training
  perplexity, so it competes with dropout and weight decay rather than
  stacking freely. *Strength:* moderate (C3)
- **R3** — Do not tie in a shallow embedding model like skip-gram, where the
  same pair of vectors scores co-occurrence directly. *Strength:* moderate
  (C6), one model on one corpus
- **R4** — Without dropout, add a regularized projection before the tied
  output embedding. *Strength:* weak (C7). One λ, one model size, superseded
  in practice by dropout
- **R5** — In an encoder-decoder with a joint subword vocabulary, a single
  embedding for encoder input, decoder input and decoder output costs little
  or no BLEU. *Strength:* weak (C8)

## Bearing on the record

**No practice cites it, and no practice covers tying.** [NOTE-tmpsdu92](NOTE-tmpsdu92.md) says
so for Gemma: the record has no practice for or against tying input and
output embeddings, a [DP-007](../../docs/design-principles.md#dp-7) gap. This paper is the evidence a practice on
the tie would need, and it is evidence, not adoption: every comparison
changes only the tie. Its limits set the practice's conditions. It is
recurrent, word-level, at most 66M parameters, single runs, with a
vocabulary it never varies.

**[NOTE-tmpsdu92](NOTE-tmpsdu92.md) is now incomplete.** Its "Tied embeddings" paragraph says
that the record's only measurement near the question points the other way:
[LIT-711](../literature.d/LIT-711.md) lists untied embeddings among the small changes that helped, in a
223M encoder-decoder. This paper is a measurement in the other direction,
at smaller scale and in a different architecture, and the record now holds
both. [LIT-711](../literature.d/LIT-711.md)'s note gives neither the untied row's numbers nor which of
its baseline's ties was removed, so the two cannot be set side by side
from the record. If the baseline shares encoder, decoder and softmax
embeddings, as T5 does, it is this paper's three-way tie, which here cost
no BLEU in two translation pairs. Both are single-codebase results at one
scale. Cramming
([LIT-681](../literature.d/LIT-681.md)) also lists untied embeddings among the changes that did not help
at its budget, a third single run.

**[LIT-tmpdxc9g](../literature.d/LIT-tmpdxc9g.md) (Gemma) and [LIT-119](../literature.d/LIT-119.md) (Falcon-H1-Tiny): adoption, with this
paper as the evidence for the reason given.** Gemma ties "to reduce model
size", and at 2B its tied 256k embedding is 21% of the model. That is the
trade this paper measured, a smaller model at no loss, but at word level and
66M parameters, not at 2B with a subword vocabulary of 256k. Falcon-H1-Tiny
ties at 90M with a 32k vocabulary, closer to the scale tested here but in a
hybrid SSM, not an LSTM. Neither report compares tied with untied.

**[SOTA-293](../practices.d/SOTA-293.md): confirms its arithmetic from another angle.** It says embedding
parameters dominate tiny models and must be counted. In Table 6 the softmax
matrix is 2.0M of the small model's 4.65M, and the tie alone moves the
all-in size by 43% (4.65M → 2.65M). A tied and an untied model of the same
architecture differ by that much in an all-in count and not at all in a
non-embedding one. The paper counts embeddings throughout, which is
[SOTA-293](../practices.d/SOTA-293.md)'s convention. It is not a second group stating the convention, so
it does not meet [SOTA-293](../practices.d/SOTA-293.md)'s `promote_when`.

**[SOTA-125](../practices.d/SOTA-125.md): no bearing on its claim.** [SOTA-125](../practices.d/SOTA-125.md) trades depth and state width
against MLP width at a fixed 90M budget. The tie is a different way to free
parameters under a budget, and this paper does not compare the two.

**[LIT-606](../literature.d/LIT-606.md), [THEORY-090](../theory.d/THEORY-090.md) and [SOTA-378](../practices.d/SOTA-378.md): a fact about their tied case, not a test
of them.** They treat Gemma-2B as the tied-embedding model where Euclidean
cosine fails and whitening by the unembedding covariance works, and
[SOTA-378](../practices.d/SOTA-378.md) records that the authors attribute the difference to the tie.
Table 4 here measures that a tied matrix takes its geometry mostly from the
output role (Out–Tied 0.65 and 0.77 in LSTMs). If that holds at Gemma's
scale, the tied matrix is an unembedding that the input side reuses, which
is consistent with whitening by the unembedding covariance being the right
operation for it. That is an inference across a roughly 40-fold scale gap and a
change of architecture, and this paper does not test it.

**[SOTA-007](../practices.d/SOTA-007.md): no bearing on BPE, one fact about joint vocabularies.** The NMT
runs learn BPE on the union of both languages, following [LIT-003](../literature.d/LIT-003.md), and Table 1
shows 85–90% of subwords shared. Three-way tying depends on that sharing.

**[LIT-545](../literature.d/LIT-545.md) and [SOTA-326](../practices.d/SOTA-326.md): no bearing.** Per-layer and n-gram embeddings add
input-side tables. This paper ties the one input table to the output and
says nothing about extra input tables.

**Vocabulary size: no evidence.** No experiment varies it.

## Limitations

- One run per arm in every table. No variance, seeds or significance tests,
  though the abstract calls the reduction significant
- All language models are word-level LSTMs or RHNs, 66M parameters or
  fewer, on small corpora. No transformer and no subword language model.
  The NMT models use subwords
- Hyperparameters are Zaremba et al.'s, tuned for the untied model. No arm
  is retuned for the tie
- Parameters are not matched. Whether a tied model beats an untied one of
  the same size, built by widening the network, is not tested
- The tie and the parameter reduction are not separated, so regularization
  and the shared-gradient argument of §3 are not distinguished
- Embedding quality is measured on the small model only (Table 3)
- Projection regularization is one λ on one model size, and its claimed
  failure on large models has no numbers
- Of this note: v1 and v2 were not compared with v3. Table 7's layout was
  reconstructed from extraction

## Open questions

- Does the tie still help a subword transformer language model at 100M+
  parameters, at matched parameters rather than matched architecture?
- Is the gain regularization alone? An untied model with the input
  embedding's capacity reduced some other way would separate the two
- How does the effect change with vocabulary size, where the embedding's
  share of parameters is the variable?
- Does Table 4's finding, that the tied matrix resembles the output
  embedding, hold in large tied transformers such as Gemma-2B?
