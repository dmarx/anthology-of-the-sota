---
status: Active
title: 'WECHSEL: Effective initialization of subword embeddings for cross-lingual transfer of monolingual language models'
version: 1
tags:
- representation-and-encoding
- adaptation-and-tuning
- model-stability
- representation-learning
date: '2026-12-09'
published: '2021-12-13'
arxiv: '2112.06598'
first_author: 'Minixhofer'
keywords:
- 'wechsel'
- 'cross-lingual-transfer'
- 'embedding-initialization'
- 'tokenizer-transfer'
- 'subword-embeddings'
- 'fasttext'
- 'bilingual-word-embeddings'
- 'orthogonal-procrustes'
- 'roberta'
- 'gpt-2'
- 'low-resource-languages'
implementations:
- github.com/cpjku/wechsel
extends:
- LIT-671
- LIT-733
compared_against:
- LIT-670
summary: >-
  Minixhofer, Paischer and Rekabsaz (2021), [ARXIV-2112.06598](https://arxiv.org/abs/2112.06598). Replace an
  English model's tokenizer with a target-language one, copy every other
  weight, and set each new token's embedding to a softmax-weighted mean of
  its 10 most similar English token embeddings, with similarity taken from
  fastText vectors aligned across the two languages. RoBERTa-base and GPT-2
  small, four languages, 250k steps (65.5B tokens) for every arm, one
  pretraining run per arm. Against random embeddings over copied inner
  layers, the RoBERTa NLI/NER average leads by 8–18 points at step 0 and
  0.6–1.0 at the end. GPT-2 perplexity ends 1–8% below either baseline. "Up to 64x less
  training effort" is French only, a token ratio at the 25k checkpoint
  where NER ties CamemBERT, and it leaves out the English pretraining. No
  mean-of-pieces baseline.
---

<!-- inactive-ok-file: SOTA-247, SOTA-438, SOTA-tmp6y5ay, SOTA-tmpsnuv0 — Proposed; named as the practices this paper bears on, each with what it does and does not show -->

# LIT-tmpsyzd7: WECHSEL: Effective initialization of subword embeddings for cross-lingual transfer of monolingual language models

Benjamin Minixhofer, Fabian Paischer and Navid Rekabsaz (2021), Johannes
Kepler University Linz, [ARXIV-2112.06598](https://arxiv.org/abs/2112.06598), submitted 13 December 2021. The
record read arXiv v2 (4 May 2022). Code and models at
github.com/cpjku/wechsel. Read in full: [NOTE-tmpaudvv](../notes.d/NOTE-tmpaudvv.md).

## Key takeaways

- **The method** (§3): keep the source model's inner (non-embedding)
  weights. Train a 50k byte-level BPE tokenizer on the target language.
  Embed every subword of both tokenizers in an aligned static space: sum
  the fastText n-gram vectors it contains, after aligning the two
  languages' fastText embeddings by orthogonal Procrustes with a bilingual
  dictionary. Each target token's embedding is then the softmax-weighted
  (τ = 0.1) mean of the source embeddings of its k = 10 nearest source
  subwords by cosine. A target subword with no known n-gram is drawn at
  random from N(mean, variance) of the source embeddings
- **Then train everything** (§4): 250k steps at batch 512 and length 512
  for every arm, 65.5B target-language tokens by the paper's own product
  (Table 1), about 4 days on a TPUv3-8, MLM for RoBERTa-base (125M) and
  CLM for GPT-2 small (117M). Medium-resource data is a 4 GiB OSCAR subset
  for French, German and Chinese and 1.6 GiB of CC-100 for Swahili
- **Baselines** (§4): *FullRand*, training from scratch, and *TransInner*
  (de Vries and Nissim 2021), the same copied inner weights with randomly
  initialized embeddings trained alone for the first 10% of steps. A
  third, Zoph-style "shuffled" source embeddings, lost slightly to
  TransInner in a preliminary German GPT-2 run and was dropped (Appendix
  E, figure only)
- **RoBERTa** (Table 2, NLI on XNLI and NER on WikiANN, fine-tuning scores
  averaged over 3 runs): the average of the two at step 0, that is
  fine-tuning straight after initialization with no continued pretraining,
  is 82.59 against 65.21 (TransInner) and 63.25 (FullRand) in French, and
  67.33 against 59.56 and 56.47 in Swahili. After 250k steps the lead over
  TransInner is 0.61, 0.74, 0.95 and 0.65 points (French, German,
  Chinese, Swahili). Over FullRand it is 2.4 to 4.6
- **GPT-2** (Table 3, held-out perplexity): at 250k steps 19.71 against
  20.13 (TransInner) and 20.47 (FullRand) in French, 26.80 against 27.76
  and 27.63 in German, 51.97 against 56.17 and 52.98 in Chinese, 10.14
  against 10.28 and 10.58 in Swahili. At step 0 WECHSEL's perplexity is
  1.7e3 to 1.4e5, so the decoder is not usable without training. At 25k
  steps in Chinese it is behind training from scratch, 71.02 against
  69.29
- **Low-resource GPT-2** (Table 4, Sundanese, Scottish Gaelic, Uyghur,
  Malagasy, 0.1–0.4 GiB each, early stopping): best perplexity 111.72
  against 151.86 and 149.46 in Sundanese, 14.01 against 14.85 and 15.93
  in Malagasy. "Best" is chosen on the same held-out set that is reported
- **Against released monolingual models** (Table 2, "Score (more
  training)"): at 250k steps NLI is 1.55, 3.15 and 1.77 points above
  CamemBERT, GBERT-base and BERT-base-Chinese. NER is 0.62 and 0.26 above
  the first two and 1.50 *below* BERT-base-Chinese. Those models saw 2.0×
  to 6.4× more target-language tokens (Table 1)
- **No freezing needed** (§5.3, Figure 4): on one German GPT-2 run of 75k
  steps per arm, freezing the inner weights for the first 10% helps
  TransInner and not WECHSEL. Figure only
- **Less data, larger gap** (Appendix F, Table 11, French GPT-2 only): on
  16 MiB, best perplexity 78.33 against 281.46 (FullRand) and 216.37
  (TransInner). On 1024 MiB, 24.66 against 27.09 and 25.15. With fastText
  trained only on the 16 MiB subsample, WECHSEL gets 97.42
- **The output side is not discussed.** The paper initializes one matrix,
  E^t, and never mentions the output layer. Both models as distributed by
  HuggingFace tie their output projection to the input embedding, so the
  initialization presumably sets both. That is the record's inference, not
  a statement in the paper

## Standing in the anthology

**Filed as the record's earliest method for giving a pretrained model a
whole new tokenizer, and its only controlled measurement of that against
training the same model from scratch.** It extends RoBERTa ([LIT-671](LIT-671.md)) and
GPT-2 ([LIT-733](LIT-733.md)) in the most literal way: the experiments are those two
English checkpoints with their inner weights copied unchanged and their
embeddings replaced, and the method has nothing to transfer without them.
It is compared against BERT ([LIT-670](LIT-670.md)) through BERT-base-Chinese, the one
released monolingual model that still beats it on a task, Chinese NER, by
1.5 F1. The later Zero-Shot Tokenizer Transfer ([LIT-tmph0tqc](LIT-tmph0tqc.md)), by the same
first author, lists WECHSEL among the heuristic initializations it
replaces, but does not run it. Its baselines are FOCUS and FVT.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Outperforms models of
comparable size trained from scratch with up to 64x less training effort"
is one language, French, at the 25k-step checkpoint. There the NER score
ties CamemBERT exactly (90.26 against 90.26) and NLI leads by 0.75. The
64× is a ratio of target-language tokens, 419.4B against 6.55B. It leaves
out the English pretraining that WECHSEL starts from, as [SOTA-438](../practices.d/SOTA-438.md)'s
HyperCloning result does for its source model. The German 39× is the same
calculation, and at that checkpoint German NER is below GBERT (89.05
against 89.46). "Improves over proposed methods for cross-lingual
parameter transfer" means TransInner, and by under one point after full
training. The 25k-step comparison is also the last step of TransInner's
embeddings-only phase, so the early gap there is partly the schedule.
Tran's method, which WECHSEL generalizes, is not run. Each pretraining
arm is one run. The fine-tuning scores are averaged over three seeds.

**What it bears on.** On [SOTA-247](../practices.d/SOTA-247.md)'s comparison it has nothing direct to
say. It has no mean-of-pieces arm, and its setting is a whole vocabulary
replaced and then trained for 65.5B tokens, not words added to a frozen
model. What it shows is that an informed initialization is worth 8–18
points over random embeddings on copied inner layers at step 0 for an
encoder, and under a point by
the end of training. On [SOTA-007](../practices.d/SOTA-007.md)'s "cannot be revised without further
training at no cost" it is supporting evidence with a price attached. A
decoder starts at perplexity in the thousands. An encoder fine-tuned with
no continued pretraining is within 3 points of CamemBERT in French and 11
behind BERT-base-Chinese. Matching CamemBERT took 6.55B tokens of further
training.

[SOTA-tmpbut5w](../practices.d/SOTA-tmpbut5w.md) takes its comparisons against TransInner as evidence that an informed initialization beats random rows (8–18 points at step 0) and that the gap decays to under a point by 65.5B tokens, and takes it as the record's first statement of that instruction.

[SOTA-tmpsnuv0](../practices.d/SOTA-tmpsnuv0.md) takes its comparison with training from scratch at equal target tokens (FullRand), and its data-size sweep, as the evidence for starting a new-language model from another language's checkpoint. [SOTA-tmp6y5ay](../practices.d/SOTA-tmp6y5ay.md) takes its "64x less training effort", which leaves the English pretraining uncounted, as the worked case of an uncharged saving. [SOTA-tmpbut5w](../practices.d/SOTA-tmpbut5w.md) takes its §5.3 freezing comparison as a condition.
