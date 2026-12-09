---
status: Read
paper: LIT-tmpsyzd7
title: 'WECHSEL: Effective initialization of subword embeddings for cross-lingual transfer of monolingual language models'
version: 1
date: '2026-12-09'
summary: >-
  New target-language tokenizer, inner weights copied, each new embedding a
  softmax-weighted mean of the 10 nearest source embeddings by similarity in
  aligned fastText space. RoBERTa-base and GPT-2 small to French, German,
  Chinese and Swahili, then 250k steps (65.5B tokens) for every arm, one
  pretraining run each. Large lead over random embeddings at step 0, under
  one NLI/NER point and 1–8% perplexity after training. The 64× saving is a
  token ratio that omits the English pretraining. Read in full at arXiv v2,
  appendix included.
---

<!-- inactive-ok-file: SOTA-247, SOTA-tmpcglct, SOTA-294, SOTA-438, SOTA-209 — Proposed; each named as a practice this reading bears on, with what it does and does not show -->

# NOTE-tmpaudvv: WECHSEL: Effective initialization of subword embeddings for cross-lingual transfer of monolingual language models

Read in full from the arXiv v2 PDF (4 May 2022) as extracted text: seven
sections, references and Appendices A–F. The plots in Figures 2, 3, 4 and
6 were not inspected. Figure 4 (freezing) and Figure 6 (the shuffled
baseline) carry results that appear nowhere else as numbers, so those two
findings are recorded only as the text states them.

## Contribution

A recipe for making a monolingual model in a new language by starting from
an English one: swap the tokenizer, copy the inner weights, and initialize
the new embedding matrix from the old one using similarity in a bilingual
static embedding space. Earlier transfer either kept the English
capability (Tran 2020, Artetxe et al. 2020) or initialized the new
embeddings at random (de Vries and Nissim 2021). WECHSEL drops the first
constraint and replaces the second, and is the first to compare such a
transfer with released monolingual models trained from scratch.

## Key insight

**The inner layers transfer across languages, so the embedding matrix is
the part that has to be guessed, and a bilingual dictionary is enough to
guess it well.** Embeddings are about a third of a base-size model (31% of
RoBERTa, 33% of GPT-2, §1). If each new token is put where its
translation-equivalents sat in the old matrix, the copied network reads
it roughly as it read the English. Static word embeddings aligned across
the two languages give those equivalents for any subword, through fastText's
n-grams. The gain is concentrated at the start of training: by the end of
65.5B tokens a random initialization on the same copied inner weights is
within a point.

## Assumptions

- A source model with subword tokenization and one learned embedding per
  token: RoBERTa-base (125M) and GPT-2 small (117M), both English, from
  HuggingFace (§4)
- Monolingual fastText vectors for both languages and a bilingual
  dictionary to align them by orthogonal Procrustes: MUSE for French,
  German and Chinese, FreeDict for Swahili, Wiktionary scrapes for the
  low-resource languages (§4)
- A new 50k-token byte-level BPE tokenizer trained on the target language.
  The paper does not test keeping the English tokenizer
- The model is then trained in full on target-language text: 250k steps,
  batch 512, length 512, peak learning rate 1e-4 (RoBERTa) or 5e-4
  (GPT-2), linear warm-up over 10% and linear decay to zero, weight decay
  0.01 (Table 6). This is a continued-pretraining setting at base scale,
  not a frozen model and not a 7B one
- Data is capped: 4 GiB of OSCAR for French, German and Chinese, CC-100
  for the rest (Swahili 1.6 GiB, Sundanese and Scottish Gaelic 0.1 GiB,
  Uyghur 0.4, Malagasy 0.2). The authors justify the cap by citing Martin
  et al. 2020 that a smaller corpus does not degrade a limited run
- Each pretraining arm is one run. The RoBERTa downstream scores are
  averaged over 3 fine-tuning runs (Table 2). GPT-2 results have no
  repeat
- The output layer is not mentioned. Both HuggingFace checkpoints tie it
  to the input embedding, so initializing E^t presumably sets both. That
  is the record's inference. RoBERTa's output bias, one entry per token, is
  not discussed either

## Key results

- **RoBERTa, step 0** (Table 2, fine-tuned with no continued pretraining):
  NLI/NER average 82.59 against 65.21 (TransInner) and 63.25 (FullRand) in
  French, 80.08 against 61.87 and 60.83 in German, 68.01 against 58.01 and
  51.09 in Chinese, 67.33 against 59.56 and 56.47 in Swahili
- **RoBERTa, 25k steps**: 85.95 against 74.66 and 76.63 in French, 78.13
  against 63.16 and 61.59 in Chinese. TransInner is at the end of its
  embeddings-only phase here, and is behind FullRand in three of the
  four languages
- **RoBERTa, 250k steps**: 86.65 against 86.04 and 82.29 in French, 85.76
  against 85.02 and 81.92 in German, 79.44 against 78.49 and 74.86 in
  Chinese, 81.22 against 80.57 and 78.84 in Swahili. NLI alone leads
  FullRand by 7.15, 6.31, 6.94 and 4.71 points (§5.1)
- **Against released models** (Table 2): CamemBERT 80.88 NLI and 90.26 NER,
  GBERT-base 78.64 and 89.46, BERT-base-Chinese 76.55 and 82.05, all
  fine-tuned by the authors. WECHSEL at 250k: 82.43/90.88, 81.79/89.72,
  78.32/80.55. Against XLM-R base it averages +3.54 NLI and +1.14 NER;
  Swahili NER is 87.39 against 87.37
- **The 64× and 39×** (§5.1, Table 1): CamemBERT's 419.4B tokens and
  GBERT's 255.6B, divided by WECHSEL's 6.55B at 25k steps. At 25k French
  NER is 90.26 against CamemBERT's 90.26 and German NER 89.05 against
  GBERT's 89.46. The tokens are batch × length × steps, and the English
  pretraining is not counted
- **GPT-2** (Table 3): perplexity at 250k steps 19.71/20.13/20.47 (French),
  26.80/27.76/27.63 (German), 51.97/56.17/52.98 (Chinese),
  10.14/10.28/10.58 (Swahili), as WECHSEL/TransInner/FullRand. At step 0
  WECHSEL is 1.7e3, 3.7e3, 2.4e4 and 1.4e5, against FullRand's 5.8–5.9e4
  and TransInner's 1.4–1.5e5. In Chinese at 25k WECHSEL is behind
  FullRand, 71.02 against 69.29, and the text says it passes FullRand only
  "towards the end of training" (§5.2.1)
- **Low-resource GPT-2** (Table 4, early stopping after 10k steps without
  improvement): best held-out perplexity 111.72/151.86/149.46 (Sundanese),
  16.43/18.62/19.53 (Scottish Gaelic), 34.33/39.06/42.82 (Uyghur),
  14.01/14.85/15.93 (Malagasy)
- **Data size** (Table 11, French GPT-2, single runs): at 16, 64, 256 and
  1024 MiB, WECHSEL 78.33, 44.75, 31.63, 24.66. FullRand 281.46, 83.43,
  43.08, 27.09. TransInner 216.37, 77.71, 35.27, 25.15. With fastText
  trained on the subsample only, WECHSEL 97.42, 49.50, 32.88, 24.75
- **Hyperparameters** (Table 7, linear probes at step 0): k = 10 and
  τ = 0.1 is the best or near-best of five settings. French probe NLI
  59.8 and POS 86.8 against FullRand's 46.3 and 60.6, CamemBERT's 63.5 and
  93.6. The LM column there (2.0e5 for WECHSEL, 5.7e6 for FullRand) does
  not match Table 3's step-0 perplexities (1.7e3, 5.9e4), and the text
  does not explain the difference
- **Variants**: WECHSEL_TFR, which builds subword vectors from
  frequency-weighted word vectors instead of n-grams, is on par (Tables 9
  and 10). Freezing the inner weights for the first 10% helps TransInner
  and not WECHSEL (§5.3, one German GPT-2 run of 75k steps per arm,
  Figure 4)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Similarity-based embedding initialization beats random embeddings on copied inner weights, at every checkpoint, after equal training | moderate | Tables 2–4: 2 architectures, 8 languages, same steps and hyperparameters. One pretraining run per arm. The final margin is under one point for RoBERTa and 1.4–7.5% perplexity for GPT-2 |
| C2 | The advantage is largest early in training | strong | Tables 2 and 3, step 0 and 25k against 250k, in every language. Partly confounded at 25k by TransInner's embeddings-only phase |
| C3 | Transfer beats training from scratch at equal tokens | moderate | Against FullRand: 2.4–4.6 points of RoBERTa average and lower GPT-2 perplexity in all eight languages at the end. Not at every checkpoint: Chinese GPT-2 at 25k is behind |
| C4 | The transferred model outperforms released monolingual models trained on up to 64× more tokens | weak | Table 2. True on NLI in three languages. NER ties CamemBERT at the 64× point, is below GBERT at the 39× point and below BERT-base-Chinese at the end. The token count leaves out the English pretraining, and the released models had different corpora and recipes |
| C5 | Freezing the inner weights at the start is unnecessary with WECHSEL | weak | §5.3: one German GPT-2 pair per condition, 75k steps, a figure with no numbers |
| C6 | The benefit grows as target data shrinks | moderate | Table 11: monotone over four sizes, French only, single runs. §5.2.2's cross-language reading of the same thing is confounded by language, as Appendix F says |
| C7 | The source and target languages need not be close | weak | §5.1: NLI gains over FullRand are similar for French, German, Chinese and Swahili. Four languages, and the GPT-2 results (§5.2.1) show a stronger dependence on similarity |
| C8 | The results support the hypothesis that deep monolingual models learn language-general abstractions | unsupported | §7. Nothing in the paper isolates what the inner layers carry |

## Method

1. **Subword vectors in a shared space** (§3.1). Align the two languages'
   fastText word vectors by orthogonal Procrustes with a bilingual
   dictionary. For each subword x in a tokenizer, u_x = Σ_{g ∈ G(x)} w_g,
   the sum of the vectors of the n-grams it contains, as fastText embeds
   an unknown word. A subword with no known n-gram gets zero
2. **Similarity** (§3.2). Cosine s_{x,y} between every target subword x
   and every source subword y
3. **Initialization**. e^t_x = Σ_{y ∈ J_x} exp(s_{x,y}/τ) e^s_y /
   Σ_{y′ ∈ J_x} exp(s_{x,y′}/τ), over the k nearest source subwords J_x,
   with k = 10 and τ = 0.1. A target subword whose u^t is zero is sampled
   from N(E[E^s], Var[E^s])
4. **Copy and train**. All non-embedding weights come from the source
   model unchanged, and the whole model then trains on the target
   language with no freezing

## Concepts

- **TransInner** — de Vries and Nissim's (2021) transfer: inner weights
  copied, embeddings random, embeddings trained alone for a fixed number
  of steps before the whole model. Here the first 10% of steps, with a
  second warm-up when the rest unfreezes
- **FullRand** — the same architecture trained from scratch in the target
  language
- **Score@0** — the downstream score from fine-tuning the model
  immediately after initialization, before any continued pretraining
- **Training effort** — target-language tokens seen, computed as batch ×
  length × steps (Table 1). English pretraining is not counted
- **Bilingualization against a new monolingual model** (§2) — whether the
  transferred model must keep its source-language ability. WECHSEL does
  not keep it

## Connections

The source models are RoBERTa ([LIT-671](../literature.d/LIT-671.md)) and GPT-2 ([LIT-733](../literature.d/LIT-733.md)), and the
from-scratch comparison includes BERT-base-Chinese from BERT ([LIT-670](../literature.d/LIT-670.md)).
The method generalizes Tran's (2020) RAMEN mapping from one nearest
subword to k with a temperature, and its baseline is de Vries and
Nissim's (2021) GPT-2 recycling. Neither is in the record, and nor are
fastText, MUSE or XLM-R. Zero-Shot Tokenizer Transfer ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)), by
the same first author two years later, files WECHSEL as one of the
heuristics a hypernetwork replaces and cites it, but its tables run FOCUS
and FVT, not WECHSEL. The dynamic-tokenization paper ([LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md)) uses
that hypernetwork. Kaplan et al. ([LIT-412](../literature.d/LIT-412.md)) build a new token's embedding
from the model's own hidden state rather than from an outside embedding
space, for words added to a frozen model. Two other embedding
initializers, arXiv 2305.14481 (FOCUS) and arXiv 2402.09977 (Fast
Vocabulary Transfer), were filed alongside this paper. The recipe has the
same shape as sparse upcycling ([LIT-227](../literature.d/LIT-227.md)) and HyperCloning ([LIT-765](../literature.d/LIT-765.md)): reuse
a paid-for checkpoint and initialize the changed part from it rather than
at random. Tying, which decides whether initializing the input embedding
also initializes the output layer, is Press and Wolf ([LIT-tmpu262a](../literature.d/LIT-tmpu262a.md)).

## Recommendations

- **R1** — To move a pretrained model to a new language with its own
  tokenizer, copy the inner weights and initialize each new token
  embedding as a similarity-weighted mean of the old embeddings, with
  similarity from aligned static embeddings, rather than at random.
  *Topic:* adaptation-and-tuning. *Status:* experimental for cross-lingual
  transfer. *Strength:* moderate (C1, C2). *Applies when:* the model will
  be trained further, and the budget is short enough that the early gap
  matters. After 65.5B tokens the gap over random embeddings is under a
  point
- **R2** — Prefer transfer to training from scratch for a monolingual
  model in a new language at base scale. *Strength:* moderate (C3),
  largest for small corpora (C6)
- **R3** — With an informed embedding initialization, do not freeze the
  inner layers at the start. *Strength:* weak (C5)
- **R4** — Count the source model's pretraining when quoting the
  training-effort saving. *Strength:* not from this paper. It is what C4
  leaves out

## Bearing on the record

**[SOTA-247](../practices.d/SOTA-247.md)** (adding a word to a frozen model from its detokenized
representation). Its baseline is mean-of-pieces initialization, which it
reports degrades Llama2-7B. WECHSEL has no mean-of-pieces arm, so it is
neither evidence for nor against that claim. Its setting differs on both
axes that matter: the whole vocabulary is replaced, not extended, and the
whole model is trained afterwards, not frozen. What it adds is a
different contrast, informed against random, and a measured decay of
that contrast with training. Its only near-mean initializer is the
fallback for tokens with no n-gram, a random draw centred on the source
mean, and that is not evaluated separately. The setting where an
initialization matters most is [SOTA-247](../practices.d/SOTA-247.md)'s, with no training, and WECHSEL's
decoder is unusable there (step-0 perplexity 1.7e3 at best).

**[SOTA-007](../practices.d/SOTA-007.md)** (BPE, and its claim that the tokenizer "cannot be revised
without further training at no cost"). This is supporting evidence with
a price attached. The decoder needs training: step-0 perplexity is 1.7e3
in French. An encoder fine-tuned on the task with no continued
pretraining scores within 3 points of CamemBERT in French and 11 below
BERT-base-Chinese. Matching CamemBERT took 6.55B tokens. The practice's
"the cheapest published route trains a model-specific hypernetwork" is a
cost comparison no paper in the record makes. WECHSEL needs no trained
component of its own, only fastText vectors and a dictionary, and its
continued training is far longer than ZeTT's 800M tokens, on a different
model and task. The sentence should say "one published route", and name
heuristic initialization as the other.

**[SOTA-294](../practices.d/SOTA-294.md)** (fit the tokenizer to a narrow corpus). WECHSEL assumes the
premise, that a tokenizer fitted to English is inefficient for another
language, and does not test it. No arm keeps the English tokenizer. It
is adoption of a target-fitted tokenizer, not evidence for one.

**[SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md)** (tie the output projection to the input embedding). The
paper does not mention the output side. Both models tie by default, so
the result is for a tied model and says nothing about tying.

**[SOTA-438](../practices.d/SOTA-438.md) and [SOTA-209](../practices.d/SOTA-209.md)** (initialize a wider or sparse model from a
smaller dense checkpoint). Same family, a different axis: reuse the
inner weights and initialize what changed from the old model rather than
at random. Like [SOTA-438](../practices.d/SOTA-438.md)'s HyperCloning, the headline saving does not
charge the source model's pretraining. It is not evidence for either
practice, which are about width and experts within one language.

**[THEORY-021](../theory.d/THEORY-021.md)** (the model builds a latent vocabulary not tied to the
tokenizer). Not tested here. That the copied inner layers work with a new
vocabulary once the embeddings are placed sensibly is consistent with it,
and nothing in the paper isolates what the inner layers carry.

No existing practice recommends WECHSEL or cross-lingual transfer by
embedding initialization. R1 is a candidate.

## Limitations

- One pretraining run per arm. Fine-tuning has 3 seeds. No variance is
  reported
- Base scale only, 117M and 125M, with source models from 2019. Whether
  the gap at the end of training grows or shrinks with model size is not
  measured
- The training-effort saving counts target-language tokens only
- The comparisons with released models mix corpus, recipe and
  tokenizer, and those models were fine-tuned by the authors
- k and τ were chosen with step-0 probes, including GPT-2 perplexity on
  the held-out set later used for evaluation (Appendix A). Low-resource
  "best perplexity" is selected on the reported held-out set, for every
  arm alike
- The TransInner comparison at 25k coincides with the end of its
  embeddings-only phase
- No mean-of-pieces or copied-overlap baseline. Tran's method, which
  WECHSEL generalizes, is not run. Table 7 and Table 3 disagree on step-0
  perplexity by about two orders of magnitude without explanation
- Two downstream tasks, as the authors say (§6.1)
- Of this note: Figures 2, 3, 4 and 6 were not inspected, so the
  freezing result and the shuffled-baseline result are as the text
  states them

## Open questions

- Does mean-of-pieces initialization in the old tokenizer (arXiv
  2402.09977), which needs no outside embeddings, close most of the gap
  WECHSEL opens over random?
- Does the step-0 advantage survive at billion-parameter scale, where a
  few billion tokens of continued training are a larger fraction of the
  budget?
- Does the output layer want the same initialization when it is untied?
- How much of the gain over FullRand is the English pretraining and how
  much the embedding initialization? TransInner answers this only at
  250k steps, where the embedding part is under a point
