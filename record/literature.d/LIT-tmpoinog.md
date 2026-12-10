---
status: Active
title: 'FOCUS: Effective Embedding Initialization for Monolingual Specialization of Multilingual Models'
version: 1
tags:
- representation-and-encoding
- adaptation-and-tuning
- model-stability
date: '2026-12-09'
published: '2023-05-23'
arxiv: '2305.14481'
first_author: 'Dobler'
keywords:
- 'embedding-initialization'
- 'vocabulary-replacement'
- 'vocabulary-extension'
- 'tokenizer-transfer'
- 'cross-lingual-transfer'
- 'language-adaptive-pretraining'
- 'sparsemax'
- 'fasttext'
- 'xlm-r'
- 'wechsel'
- 'low-resource-languages'
implementations:
- github.com/konstantinjdobler/focus
compared_against:
- LIT-tmph0tqc
summary: >-
  Dobler and de Melo (2023), [ARXIV-2305.14481](https://arxiv.org/abs/2305.14481), EMNLP 2023. Give XLM-R base
  a 50k language-specific vocabulary in place of its 250k one. Copy the
  embeddings of tokens the two vocabularies share, and set each new token to
  a sparsemax-weighted mean of the shared tokens' embeddings, weighted by
  similarity in fastText embeddings trained on target-language text. Before
  any training, MLM loss is 4.0–8.2 against 22–25 for randomly mapped
  embeddings and 8.3–11.2 for WECHSEL. After 12.8B tokens of further MLM,
  no run reported as repeated, the downstream gains are about a point: XNLI average
  75.9 against 74.5 for random (trained 20% longer), 75.5 for WECHSEL and
  75.5 for the original vocabulary with the same training. WECHSEL leads on
  WikiANN, and the original vocabulary leads on German XNLI. Encoder only.
---
<!-- inactive-ok-file: SOTA-tmpuar2p, SOTA-tmpvmvtn — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpoinog: FOCUS: Effective Embedding Initialization for Monolingual Specialization of Multilingual Models

Konstantin Dobler and Gerard de Melo (2023), Hasso Plattner Institute and
University of Potsdam, [ARXIV-2305.14481](https://arxiv.org/abs/2305.14481), submitted 23 May 2023. EMNLP 2023
main conference. The record read arXiv v2 (6 November 2023). Code and
checkpoints on GitHub. Read in full: [NOTE-tmp39oie](../notes.d/NOTE-tmp39oie.md).

## Key takeaways

- **The method** (§2): train a 50k SentencePiece Unigram tokenizer on the
  target language. Tokens in both the new and the old vocabulary keep their
  pretrained embeddings unchanged. For every other token, train 300-d
  fastText embeddings on target text pre-tokenized with the new tokenizer,
  take its cosine similarity to every shared token in that space, turn the
  similarities into weights with sparsemax, and set the new embedding to the
  weighted mean of the shared tokens' *pretrained* embeddings. No bilingual
  dictionary and no alignment of embedding spaces. Tokens under fastText's
  minCount of 10 are drawn from a normal with the source matrix's
  per-dimension mean and variance (Appendix B)
- **The setting** (§3): XLM-R base only, 278M parameters, a masked-language
  encoder. All Transformer layers are transferred and only the embedding
  matrix is new. The model is then trained further on CC100 text in the
  target language, which XLM-R had already seen: 50M sequences of 256
  tokens, 12.8B tokens, 390,625 steps at a constant 5 × 10⁻⁵, same
  hyperparameters for every language. Five target languages: German (18 GB),
  Arabic (5.4 GB), Swahili (0.3 GB), Hausa and isiXhosa (0.06 and 0.03 GB)
- **Overlap is large** (Appendix B, Tables 7 and 8): 8,333 to 18,986 of the
  50k target tokens are already in XLM-R's vocabulary. In a 500-token
  sample of the German overlap, classified by one author, 46% are German
  words or pieces, 18% English or code-switched, 10% names, 9% symbols and
  numbers, 17% unassignable
- **At initialization, no training** (Table 4, ten languages): MLM loss on
  held-out text. FOCUS 4.0 (German) to 8.2 (Luxembourgish). Random 21.9 to
  25.5. WECHSEL 8.3 to 11.2 where it can run. FOCUS restricted to
  number, punctuation and whitespace overlap ("Symbolic Overlap") 8.1 to
  10.7, which is worse than WECHSEL on German and Arabic. No loss for the
  original XLM-R, or for any trained model, is given beside these numbers
- **After 12.8B tokens** (Tables 2 and 3, fine-tuned over five seeds).
  Averages over German, Arabic and Swahili, with the original vocabulary
  plus the same further training as the reference:
  XNLI 75.9 for FOCUS, 75.5 original, 75.5 WECHSEL, 74.5 random.
  QA 75.6, 75.0, 75.1, 74.2. WikiANN 87.1, 86.9, 87.3, 86.4. On NER in
  four languages (GermEval, MasakhaNER) 88.4 against 88.3 original and 87.8
  random. Most per-language gaps between FOCUS, WECHSEL and the original
  vocabulary are inside one standard deviation of fine-tuning
- **The random baseline is not random vectors.** It assigns the pretrained
  embeddings to the new tokens in random order, after Zoph et al.
  Then it trains the embeddings alone for 10M sequences (20% more steps)
  before the full run (§3.1, Figure 2)
- **Extending the vocabulary is the worst option measured** (§4). Adding
  30k language-specific tokens to XLM-R's 250k scored below keeping the
  original vocabulary on every average, with FOCUS or random for the new
  tokens: WikiANN 85.8 and 85.6 against 86.9
- **Size and speed**: a 50k vocabulary takes XLM-R base from 278M to 124M
  parameters, by count. The "40% faster" is one timing on two A100s against
  the *extended* 273k vocabulary, not against the original 250k (footnote
  4). About 10k of each 50k vocabulary are single CJK characters and emoji
  that SentencePiece's default character coverage admitted (Appendix A), so
  the working vocabulary is nearer 40k

## Standing in the anthology

**Filed as the record's reference for the similarity-weighted heuristic
that later tokenizer-transfer work measures itself against.** It is the
method Zero-Shot Tokenizer Transfer ([LIT-tmph0tqc](LIT-tmph0tqc.md)) was compared with most
widely. That paper's hypernetwork beat FOCUS with no further training on
XLM-R XNLI, 71.2 against 68.6 (original 72.6), and by far more on
Mistral-7B, 73.0 against 55.6, with FOCUS at 0.0 pass@1 on Python. After
800M tokens of continued training on Mistral-7B it still led, 74.9 against
68.7. Taken together the two papers locate FOCUS. It is a good starting
point for an encoder that will then be trained for billions of tokens, and
a poor one for a decoder used as it is. WECHSEL (arXiv 2112.06598) and Fast
Vocabulary Transfer (arXiv 2402.09977) are filed alongside it.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Outperforms random
initialization and previous work in language modeling and on a range of
downstream tasks" is clearest in language modeling only before training
(Table 4). Over training, the paper's own §4 says WECHSEL "catches up", and
FOCUS's lower final loss than random is read from Figure 2, not tabled.
Downstream, FOCUS is behind WECHSEL on WikiANN (87.1 against 87.3), behind
random and WECHSEL on Arabic TyDiQA (79.1 against 79.3 and 79.4), and
behind the original vocabulary on German XNLI (78.3 against 78.9). "FOCUS
significantly outperforms all other initialization methods" (§4) rests on
no significance test. The five seeds are fine-tuning seeds: the paper
does not say any 12.8B-token run was repeated, so each pretrained model is
one run.

**The claim about unseen languages rests on loss at initialization alone.**
Four or five languages (see [NOTE-tmp39oie](../notes.d/NOTE-tmp39oie.md) on Scottish Gaelic) get only the
Table 4 number, with no further training and no downstream task. The
authors' Limitations section says more evaluation on unseen languages and
scripts is "needed to substantiate" it.

**What no arm isolates.** No baseline copies the shared tokens and fills
the rest at random or with a plain mean. So the gap to random in Table 4
does not separate copying 8k–19k pretrained embeddings from the
sparsemax-weighted combination. Symbolic Overlap is the nearest test: with
almost nothing copied, loss is still 8.1–10.7 against random's 22–25.

[SOTA-tmpbut5w](../practices.d/SOTA-tmpbut5w.md) takes its Table 4 and Table 2 comparisons against shuffled-random rows as evidence for initializing from old rows, and treats its similarity weighting as an alternative to the plain mean, since no paper compares the two after training.

[SOTA-tmpuar2p](../practices.d/SOTA-tmpuar2p.md) takes its extension arms, below keeping the original vocabulary on every average, as the evidence for not extending a multilingual vocabulary, and [SOTA-tmpvmvtn](../practices.d/SOTA-tmpvmvtn.md) takes its Appendix A count of about 10k single-character tokens per vocabulary as an observation about character coverage.
