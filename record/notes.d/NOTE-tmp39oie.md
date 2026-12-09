---
status: Read
paper: 'LIT-tmpoinog'
title: 'FOCUS: Effective Embedding Initialization for Monolingual Specialization of Multilingual Models'
version: 1
date: '2026-12-09'
summary: >-
  XLM-R base given a 50k language-specific vocabulary: shared tokens keep
  their embeddings, new ones get a sparsemax-weighted mean of the shared
  tokens' embeddings, weighted by fastText similarity. Before training, MLM
  loss 4.0–8.2 against 22–25 random and 8.3–11.2 WECHSEL. After 12.8B tokens
  of MLM, no run reported as repeated, downstream averages within about a point of
  WECHSEL and of the original vocabulary. No arm copies the overlap and
  fills the rest naively. Read in full at arXiv v2, appendix included.
---
<!-- inactive-ok-file: SOTA-247, SOTA-294, SOTA-tmpcglct — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmp39oie: FOCUS: Effective Embedding Initialization for Monolingual Specialization of Multilingual Models

Read in full from the arXiv v2 PDF (6 November 2023) as extracted text:
six sections, Limitations, Ethics, references and Appendices A and B. The
paper appeared at EMNLP 2023, and that version was not compared with v2.
The curves in Figure 2 were not inspected. Their axes survived extraction,
and no loss value from them is used here. Every number below is from a
table or the text.

## Contribution

A way to initialize the embedding matrix for a new tokenizer from a
multilingual model's own embeddings, using only unlabelled text in the
target language. Earlier work either kept or extended the multilingual
vocabulary, or, as WECHSEL did, aligned word embeddings across two
languages with a bilingual dictionary. FOCUS needs neither. Its argument
for replacing rather than extending the vocabulary is that a language uses
only a fraction of XLM-R's 250k tokens, so a 50k vocabulary makes a model
55% smaller.

## Key insight

**Anchor the new vocabulary on the tokens it shares with the old one.**
Tokens present in both keep their trained embeddings, which are already in
the space the rest of the network reads. Every other token is placed in that
space as a sparse convex combination of those anchors. Cheap static
embeddings trained on target-language text choose the weights, so they
decide only which anchors a new token sits near, never the vector itself.
A multilingual source vocabulary makes the anchor set large: 8k to 19k of
50k tokens here.

## Assumptions

- A shared token means roughly the same in source and target. The authors
  name false friends as the case where it fails (§2, footnote 6)
- Source and target tokens must match as strings. Matching is exact,
  including case and the word-start marker, except for tokens of only
  digits, punctuation or whitespace, which are matched ignoring both
  (Appendix B). All experiments use XLM-R-style tokenizers, so the
  canonicalization across tokenizer families that the code provides is
  not tested
- An encoder trained by masked language modelling. XLM-R base (278M) is the
  only source model. "Only BERT-like Transformer models" (Limitations)
- Unlabelled target text in quantity for further training: the method is
  evaluated only after 12.8B tokens of it. For the five main languages this
  is CC100, which XLM-R was pretrained on, so no new data is introduced
  (§3.2). For Hausa (0.06 GB) and isiXhosa (0.03 GB), 12.8B tokens is many
  epochs, a point the paper does not discuss
- The output side is not discussed. XLM-R's MLM head is tied to its input
  embedding in the released implementation, so initializing one sets the
  other, but the paper never says so or says how the per-token output bias
  was set. The downstream results discard that head
- Same hyperparameters for every language and arm: batch 128 × 256 tokens,
  AdamW without weight decay, 5M-sequence warmup then constant 5 × 10⁻⁵
  (Table 5). No learning-rate search per arm

## Key results

- **Initialization alone** (Table 4, MLM loss on held-out text, no
  training, one evaluation each). German, Arabic, Swahili, isiXhosa, Hausa:
  random 24.0, 24.1, 24.2, 25.5, 23.7. FOCUS 4.0, 5.2, 4.8, 7.6, 6.0.
  WECHSEL 8.3, 9.8, 11.2, and not run on isiXhosa or Hausa. Scottish Gaelic,
  Luxembourgish, Cebuano, Samoan, Hmong: random 21.9–24.4, FOCUS 4.9–8.2,
  WECHSEL 10.1–11.1 where run. FOCUS with fastText token vectors derived
  from word vectors, as WECHSEL derives them, is worse in every language
  where both run, by 0.3 to 1.4. FOCUS with only symbolic overlap scores
  8.1–10.7
- **After further training: NLI and QA** (Table 2, mean ± sd over five
  fine-tuning seeds). XNLI German / Arabic / Swahili: original vocabulary
  off the shelf 78.8 / 74.8 / 69.1. With the same further training as the
  other arms (LAPT) 78.9 / 75.1 / 72.4. Random 77.6 / 74.6 / 71.2. WECHSEL
  78.2 / 76.0 / 72.3. FOCUS 78.3 / 76.5 / 72.9. GermanQuAD and TyDiQA:
  LAPT 70.5 / 78.9 / 75.8, random 69.1 / 79.3 / 74.2, WECHSEL 70.5 / 79.4
  / 75.5, FOCUS 71.3 / 79.1 / 76.5 (the Swahili sd is 1.5)
- **After further training: NER** (Table 3). WikiANN averages: LAPT 86.9,
  random 86.4, WECHSEL 87.3, FOCUS 87.1. GermEval and MasakhaNER (German,
  Swahili, Hausa, isiXhosa): LAPT 86.8 / 92.5 / 85.6 / 88.3, random 85.9 /
  92.3 / 85.0 / 87.4, FOCUS 86.6 / 92.6 / 86.0 / 88.5. WECHSEL has no
  fastText word vectors for Hausa or isiXhosa
- **Vocabulary extension** (Tables 2 and 3): 30k tokens added to the 250k,
  then the same further training. Random and FOCUS for the new tokens:
  XNLI 74.9 and 75.2, QA 74.6 and 74.7, WikiANN 85.6 and 85.8, all below
  keeping the original vocabulary (75.5, 75.0, 86.9)
- **Further training itself** (Tables 2 and 3, original vocabulary): off
  the shelf against LAPT, XNLI 74.2 → 75.5, QA 74.5 → 75.0, WikiANN 86.2 →
  86.9, GermEval/MasakhaNER 87.1 → 88.3. Swahili XNLI 69.1 → 72.4,
  isiXhosa NER 85.5 → 88.3. GermanQuAD falls 71.3 → 70.5
- **Size and speed** (§1, footnotes 3 and 4): 278M → 124M parameters
  (1.1 GB → 0.5 GB). Training with the 50k vocabulary is "40% faster" than
  with the extended 273k one, measured on two A100 80GB. Neither replacement
  against the original 250k vocabulary nor inference is timed

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | FOCUS initializes a replaced vocabulary far better than random mapping, before any training | strong | Table 4: ten languages, margins of 14–20 loss units. One evaluation each, but the margins dwarf any plausible noise |
| C2 | FOCUS initializes better than WECHSEL before training | moderate | Table 4: six languages where WECHSEL runs, 8.3–11.2 against 4.0–8.2. WECHSEL is run with English fastText vectors only and no copying of shared tokens, a configuration the authors chose for a multilingual source (§3.1) |
| C3 | FOCUS's advantage survives 12.8B tokens of further training | weak | Tables 2 and 3: about +1.4 over random on XNLI and QA averages, +0.4 to +0.5 over WECHSEL, −0.2 against WECHSEL on WikiANN. Per-language gaps to WECHSEL mostly inside one sd. One pretraining run per arm. The authors say WECHSEL "catches up" in loss (§4) |
| C4 | Replacing the vocabulary with FOCUS beats keeping the original one, given the same further training, for medium- and low-resource languages | weak | Arabic XNLI +1.4, Swahili XNLI +0.5, Hausa NER +0.4, isiXhosa +0.2, Arabic WikiANN +0.8, Swahili WikiANN 0.0. One run per arm, and many gaps inside one sd. Loses on German XNLI (−0.6) |
| C5 | Extending the vocabulary is worse than keeping it | moderate | Tables 2 and 3: every average, both initializations, three task families. Consistent with Ebrahimi and Kann (2021) on 30 languages, per §4 |
| C6 | FOCUS works for languages XLM-R was not pretrained on | weak | Table 4 only: loss at initialization, no further training, no downstream task. The authors' Limitations calls for more evidence |
| C7 | Training token-level fastText directly beats WECHSEL's word-to-token vectors as the auxiliary space | moderate | Table 4: lower loss in all six languages where both run. At initialization only |
| C8 | Even with only symbols, numbers and whitespace shared, FOCUS gives a usable initialization | moderate | Table 4: 8.1–10.7 against random's 22–25. Worse than WECHSEL on German and Arabic. At initialization only |

## Method

1. Train a 50k SentencePiece Unigram tokenizer on target text, as XLM-R's
   was trained
2. For each token o in both vocabularies, copy XLM-R's embedding (Eq. 1)
3. Train 300-d fastText on target text pre-tokenized with the new
   tokenizer, 3 epochs (1 for German), minCount 10 (Appendix B)
4. For each additional token a, compute cosine similarity in fastText space
   to every shared token (Eqs. 2, 3) and map the vector of similarities to
   weights with sparsemax, which zeroes most of them (Eqs. 4, 5)
5. Set a's embedding to the weighted sum of the shared tokens' XLM-R
   embeddings (Eq. 6). Tokens below minCount get a draw from a normal with
   the source matrix's per-dimension statistics
6. Continue MLM training of the whole model on target text (§3.2)

## Concepts

- **Vocabulary replacement** — the new tokenizer's vocabulary is the whole
  vocabulary. Contrast with **extension**, where new tokens are appended to
  the original 250k
- **Overlap** — tokens that are identical strings in both vocabularies,
  O = V_s ∩ V_t. **Additional tokens** are the rest, A = V_t \ O
- **Symbolic Overlap** — the ablation that restricts O to tokens of only
  numbers, punctuation and whitespace
- **LAPT** — language-adaptive pretraining: continued MLM on unlabelled
  target-language text (Chau et al. 2020)
- **Random initialization**, in this paper — the pretrained embeddings
  assigned to new tokens in random order, plus 10M sequences of
  embedding-only training before the full run

## Connections

The direct predecessor is WECHSEL (arXiv 2112.06598, Minixhofer et al.
2022), filed alongside, which places new tokens by similarity in fastText
spaces aligned across two languages with a bilingual dictionary. FOCUS drops
the alignment by staying in the target language and anchoring on shared
tokens. Tran (2020) used sparsemax in a similar way. Ostendorff and Rehm
(2023) do the same with a small Transformer's embeddings as the auxiliary
space, on German decoders. The random-mapping baseline is Zoph et al.
(2016), and the embedding-only warm-up is de Vries and Nissim (2021).

Zero-Shot Tokenizer Transfer ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)) later measured FOCUS as a
baseline with no further training, which this paper never does. On XLM-R
XNLI with 50k language-specific tokenizers FOCUS was 68.6 against the
original 72.6, the hypernetwork's 71.2, and 68.4 for FVT, the plain mean
of a token's pieces (arXiv 2402.09977, filed alongside). On Mistral-7B it
was 55.6 against 76.9, and its error correlated with token overlap
at r² = 0.58 ([NOTE-tmpjemuv](NOTE-tmpjemuv.md)). So FOCUS's own evidence, which is always
after billions of tokens of training, and ZeTT's, which is the
zero-shot case, cover different regimes.

The size argument is the one Chung et al. ([LIT-tmpdm53d](../literature.d/LIT-tmpdm53d.md)) make about
multilingual encoders: XLM-R base's 250k × 768 embedding is about 192M of
its 278M parameters. That is why a 50k vocabulary gives 124M. Chung et al.
attack it by decoupling the embeddings, and FOCUS by specializing the
vocabulary to one language.

## Recommendations

- **R1** — To give a pretrained multilingual encoder a language-specific
  tokenizer, copy the embeddings of shared tokens and initialize the rest
  as a sparse, similarity-weighted mean of the shared tokens' embeddings,
  then continue pretraining. *Topic:* representation-and-encoding.
  *Status:* experimental. *Strength:* strong at initialization (C1), weak
  after training (C3). *Applies when:* an encoder, unlabelled target text in
  billions of tokens, and a source vocabulary that already covers the
  language in part
- **R2** — For a medium- or low-resource language, replace a multilingual
  vocabulary rather than extend it. *Strength:* moderate against extension
  (C5), weak against keeping the original vocabulary (C4). *Applies when:*
  the language is not high-resource. For German, keeping the original
  vocabulary was as good or better
- **R3** — Train the auxiliary embeddings directly on the new tokenizer's
  tokens, not derived from word vectors. *Strength:* moderate, at
  initialization only (C7)
- **R4** — Set SentencePiece's character coverage below its 100% default
  when training a vocabulary on noisy web text, or about 10k of a 50k
  vocabulary goes to single characters that rarely occur. *Strength:* an
  observation (Appendix A), not measured

## Bearing on the record

**[SOTA-247](../practices.d/SOTA-247.md)** recommends adding a word to a *frozen decoder* from the
model's own detokenized representation, and its baseline is
mean-embedding initialization, the mean of the word's sub-token
embeddings, which its consensus note says degrades the model on
Llama2-7B. This paper bears on that claim only indirectly. It runs no
mean-of-pieces arm. Its own initialization is a mean, but of *shared
vocabulary tokens chosen by similarity*, not of the new token's pieces.
Its model is never frozen. It is neither evidence for nor contradiction of
[SOTA-247](../practices.d/SOTA-247.md). The one thing it adds is that a convex combination of existing
embeddings lands near the space the network reads (loss 4.0–8.2 against
22–25 random), which is the premise both methods share. The mean-of-pieces
comparison on XLM-R that [SOTA-247](../practices.d/SOTA-247.md)'s consensus note already cites is
[LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)'s FVT row, not this paper.

**[SOTA-007](../practices.d/SOTA-007.md)** says the tokenizer "cannot be revised without further training
at no cost" and points to the hypernetwork route. This paper is evidence
for the first half on an encoder. No arm is evaluated downstream without
training, and every downstream number follows 12.8B tokens of MLM. It adds
something [SOTA-007](../practices.d/SOTA-007.md) lacks. With that training, a revised vocabulary at
least matched the original given the same training on Arabic, Swahili,
Hausa and isiXhosa (+0.0 to +1.4 points), lost on German XNLI (−0.6), and
made the model 55% smaller. That is one model of 278M and one run per arm.
[SOTA-007](../practices.d/SOTA-007.md) also calls the hypernetwork "the cheapest published route". By
compute FOCUS is cheaper: one fastText run per target tokenizer, against
about 3.1B tokens of hypernetwork training per base model. By loss without
training it is worse ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)). "Cheapest" should become "best
measured".

**[SOTA-033](../practices.d/SOTA-033.md)** recommends continued pretraining before fine-tuning, on domain
data. The original-vocabulary arms here are evidence for the same move
along a different axis, language. Off the shelf against LAPT, XNLI averages
74.2 against 75.5 and NER on four languages 87.1 against 88.3, with the
largest gains in the smaller languages (Swahili XNLI +3.3, isiXhosa NER
+2.8). German QA fell 0.8. It is evidence, one run per arm, and it is not
the paper's subject.

**[SOTA-294](../practices.d/SOTA-294.md)** fits a small tokenizer to a narrow corpus and trains from
scratch. This paper fits a tokenizer to one language and *transfers* a
trained model to it. The two agree in direction, that a vocabulary fitted
to the data beats a general one, and they are not the same practice. No
contradiction.

**[SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md)** (tying) is not moved. XLM-R ties its MLM head, the paper
never mentions the output side, and every downstream result discards that
head.

**No practice in the record covers R1 or R2.** R2's comparison against
extension is the better-controlled of the two (C5). R1's downstream margin
over the alternatives is about a point, from single pretraining runs on one
encoder. [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md) shows the heuristic does badly with no training on a
decoder.

## Limitations

- One source model: XLM-R base, 278M, a masked-language encoder. No
  decoder, no larger model
- Each of the roughly 30 further-training runs appears to be a single run.
  Five seeds are stated for fine-tuning only (Appendix A)
- The random baseline is a stronger one than it is named: pretrained
  vectors, plus 20% more steps
- WECHSEL is run in a configuration the authors adapted for a multilingual
  source (English word vectors only), and does not copy shared tokens. It
  is not WECHSEL's own setting, monolingual English to one target
- No arm copies the overlap and fills the rest at random or with a plain
  mean, so the effect of copying and the effect of the weighted mean are
  not separated
- The unseen-language claim rests on loss at initialization alone. The
  body names Luxembourgish, Cebuano, Samoan and Hmong as unseen by XLM-R
  (§4). Table 4's header also puts Scottish Gaelic under "not part of
  XLM-R's pretraining", and XLM-R's 100 CC100 languages include it (gd).
  The record did not resolve this against the paper's code
- The 40% speed-up is against the extended 273k vocabulary, one timing.
  The 55% size cut is a parameter count
- Of this note: Figure 2 was not inspected, so the loss-over-training
  comparison is recorded only as the text describes it

## Open questions

- With the same further training, does copying the overlap and filling
  the rest with a plain mean, or at random, close most of FOCUS's gap?
  That arm is missing
- How many tokens of further training does FOCUS save against WECHSEL or
  random, measured where their curves meet? The paper argues the gain is
  larger with less compute (§4) and shows no short-training arm
- Does the advantage over keeping the original vocabulary survive repeated
  pretraining runs? Most gaps are under one fine-tuning sd
- On a decoder, how does FOCUS plus a few hundred million tokens compare
  with [SOTA-247](../practices.d/SOTA-247.md)'s read-out for adding words, rather than replacing the
  vocabulary?
