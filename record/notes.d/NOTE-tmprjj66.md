---
status: Read
paper: 'LIT-tmpnfi8d'
title: 'Fast Vocabulary Transfer for Language Model Compression'
version: 1
date: '2026-12-09'
summary: >-
  Replace BERT-base's tokenizer with a smaller one fitted to the task's text,
  initialize each new token as the mean of its old pieces' embeddings, then
  one epoch of in-domain MLM and fine-tuning. Mean beats random
  initialization in all 24 cells, by 0.5–12.1 F1; against the original
  tokenizer it costs 0.03–1.56 points at full vocabulary size. Three English
  tasks, mean of 3 runs, no variance. The size saving is a parameter count
  and the speedup's measurement is not described.
---
<!-- inactive-ok-file: SOTA-247, SOTA-293, SOTA-294, SOTA-420, SOTA-tmpcglct — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmprjj66: Fast Vocabulary Transfer for Language Model Compression

Read in full from the arXiv v1 PDF (15 February 2024) as extracted text:
five sections and references, no appendix. The tables were checked against
the rendered pages. Figure 1 is a sketch, Figure 3 the sequence-length
histograms that Table 1 summarizes, and Figure 4 a replot of the ADE rows
of Tables 2 and 3 against model size. The text names no venue, and no other
version was compared.

## Contribution

A measurement of vocabulary transfer as a compression method rather than an
accuracy one. Earlier work (Samenko et al., VIPI) transferred a pretrained
model to a domain tokenizer to improve the fine-tuned model. This paper
fits a smaller tokenizer to the task's own text, carries the embeddings
over with a simpler rule, and reports F1, parameter count and speed
together, alone and after DistilBERT-style distillation.

## Key insight

**A new token's pieces under the old tokenizer already have embeddings, and
their mean is a good enough place to start training from.** Tokens the two
vocabularies share keep their rows, which Eq. 2 covers as the one-piece
case. Only the rows nobody has seen need a guess, and the guess is the
average of the rows that used to spell the token. The paper's evidence for
"good enough" is the comparison with random rows, PVT, which loses in every
cell.

## Assumptions

- An encoder, BERT-base cased: 12 layers, 28,996 WordPieces, about 108M
  parameters, 22.3M of them in the input embedding (the record's
  arithmetic, which matches Table 5's ΔSize column)
- The new tokenizer is trained on the in-domain dataset itself, that is on
  the task's training text, not on a separate domain corpus. The algorithm
  is not named; Figure 2's `##` pieces suggest WordPiece
- Further training after initialization: one epoch of MLM on the in-domain
  data, then up to 10 epochs of fine-tuning with early stopping (§3, §4.1).
  The in-domain data are small: 16,716, 60,000 and 14,042 training examples
  (Table 4). At the Table 1 lengths that is roughly 0.35M, 7.7M and 0.24M
  tokens per epoch, by the record's arithmetic
- Whether the original-tokenizer baseline also received the MLM epoch is
  not stated. "We kept such a tuning stage in all our experiments" (§3)
  reads as the transfer arms; if the baseline skipped it, every FVT row
  also carries a task-adaptive pretraining step the baseline lacked
- English only, three tasks, one model. Each configuration 3 runs with
  different random initializations; only means are reported

## Key results

- **Sequence length** (Table 1, average tokens per example, Tgen / T100 /
  T75 / T50 / T25): ADE 31 / 21 / 22 / 23 / 26; LEDGAR 155 / 131 / 131 /
  132 / 135; CoNLL03 19 / 17 / 17 / 18 / 20
- **F1 without distillation** (Table 2). Original tokenizer: ADE 90.80,
  LEDGAR 80.93, CoNLL03 89.43. FVT at T100 / T75 / T50 / T25: ADE 90.77 /
  90.40 / 90.07 / 90.27; LEDGAR 80.60 / 80.93 / 80.93 / 81.03; CoNLL03
  87.87 / 87.90 / 86.87 / 86.17. PVT (random new rows): ADE 82.57 / 82.47 /
  83.07 / 83.57; LEDGAR 80.07 / 80.33 / 80.23 / 80.20; CoNLL03 84.53 /
  84.63 / 84.43 / 83.47
- **F1 with distillation** (Table 3). The distilled student with the
  original tokenizer: ADE 90.47, LEDGAR 78.37, CoNLL03 86.90. FVT at T100:
  89.47, 78.33, 84.63. PVT at T100: 79.13, 76.97, 81.13. FVT leads PVT in
  every cell, by up to 12.13 (ADE, T50)
- **Compression and speed** (Table 5, relative to the undistilled
  original). FVT alone: size 0%, −5.1%, −10.3%, −15.4% for T100 to T25;
  speedup ADE 1.40 / 1.35 / 1.32 / 1.20, LEDGAR 1.21 / 1.21 / 1.10 / 1.09,
  CoNLL03 1.07 / 1.07 / 1.02 / 0.99. With distillation: size −39.3% to
  −55.0%, speedup 2.76 down to 1.96. ΔF1 in this table is relative, in
  percent: FVT alone +0.12% to −3.65%, with distillation −1.47% to −7.04%

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Initializing new tokens as the mean of their old pieces beats random initialization | moderate | Tables 2, 3: all 24 cells, 0.5–12.1 F1. One model, three tasks, means of 3 runs, no variance. Margins on LEDGAR (0.5–2.0) are within what seed noise might be on a 3-run mean |
| C2 | An in-domain tokenizer with FVT costs little F1 | moderate on ADE and LEDGAR, weak on CoNLL03 | Table 2: −0.33 to +0.10 points on LEDGAR, −0.03 to −0.73 on ADE, −1.53 to −3.26 on CoNLL03. Whether the baseline had the MLM epoch is not stated |
| C3 | The more specialized the domain, the more the in-domain tokenizer shortens inputs and speeds inference | moderate for length, weak for speed | Table 1 measures length directly (ADE −32%, LEDGAR −15%, CoNLL03 −11%). Table 5 speedups follow that order, but how they were measured is not described |
| C4 | Vocabulary size should be treated as a hyperparameter; smaller is not always worse | weak | Table 2: LEDGAR rises from T100 to T25, ADE is lowest at T50. The differences are under one point and seed variance is unreported |
| C5 | VT and KD are complementary: "no harm in applying them together" | weak | Table 3: FVT costs 1.00 points on the distilled ADE model against 0.03 on the full one, 2.27 against 1.56 on CoNLL03, and 0.04 against 0.33 on LEDGAR. No distillation-only speed row |
| C6 | FVT gives a "15%+" parameter reduction with almost no F1 loss | strong as arithmetic, only at T25 | Table 5: the embedding rows removed. At T100 the reduction is zero |
| C7 | The in-domain MLM stage helps | unsupported here | §3: "preliminary experiments" and Samenko et al. No numbers |

## Method

1. Train T_in on the in-domain dataset with vocabulary size 100%, 75%, 50%
   or 25% of BERT's 28,996
2. For each token t in T_in's vocabulary, split it with the original
   tokenizer and set E_in(t) to the mean of the original embeddings of the
   pieces (Eq. 2). A shared token is its own single piece and keeps its row
   (Eq. 1)
3. One epoch of MLM on the in-domain data
4. Fine-tune on the task: learning rate 3·10⁻⁵, batch 64, up to 10 epochs
   with early stopping

The distilled variant (§3.1) first builds a 6-layer student by Sanh et
al.'s triple loss (distillation, MLM and cosine embedding), keeping the
token-type embeddings and pooler, distils it once on general text and
again on the in-domain data with the unadapted teacher, and only then
applies steps 1–4. Transfer comes after distillation because a student
whose input embeddings differ from the teacher's would distil poorly
(after Kim and Hassan). That ordering is argued, not tested.

## Concepts

- **Vocabulary transfer (VT)** — replacing a pretrained model's tokenizer
  and initializing the new embedding matrix from the old one
- **FVT** — this paper's rule: a new token's embedding is the mean of the
  old embeddings of its pieces under the old tokenizer
- **VIPI** — Samenko et al.'s rule, which averages over all minimal
  partitions of the new token into old tokens; FVT takes the old
  tokenizer's one partition instead
- **PVT** — partial transfer: shared tokens keep their embeddings, new
  tokens are random. The paper's baseline
- **T_gen, T_100 … T_25** — the original tokenizer, and in-domain
  tokenizers at that percentage of its vocabulary size

## Connections

VIPI (Samenko et al. 2021) is the method FVT simplifies and DistilBERT
(Sanh et al. 2019) is the distillation recipe; neither is in the record.
The general idea of distillation is Hinton et al. ([LIT-680](../literature.d/LIT-680.md)), whose
temperature recipe [SOTA-420](../practices.d/SOTA-420.md) files; this paper uses the DistilBERT variant
and varies nothing about it. The in-domain MLM epoch is task-adaptive
pretraining in the sense of Gururangan et al. ([LIT-034](../literature.d/LIT-034.md), [SOTA-033](../practices.d/SOTA-033.md)), though
the paper credits Samenko et al. for it. Later work in the record treats
FVT as the heuristic baseline: Zero-Shot Tokenizer Transfer ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md))
and dynamic tokenization ([LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md)) both beat it with a hypernetwork,
zero-shot. The sibling initializers WECHSEL (arXiv 2112.06598) and FOCUS
(arXiv 2305.14481) are not compared here.

## Recommendations

- **R1** — When moving a trained model to a new tokenizer and training it
  afterwards, initialize each new token's embedding as the mean of the
  embeddings of its pieces under the old tokenizer, not at random.
  *Topic:* representation-and-encoding. *Status:* standard as a baseline.
  *Strength:* moderate (C1). *Applies when:* the model will be trained on
  in-domain text after the swap; for a frozen model see [SOTA-247](../practices.d/SOTA-247.md)
- **R2** — To compress an encoder for one specialized domain, fit a smaller
  tokenizer to the domain text and transfer with R1; expect the most from
  the most specialized text. *Strength:* weak for the speed (C3), strong
  for the size arithmetic (C6). *Applies when:* the embedding table is a
  large share of the model, as in BERT-base (21%)
- **R3** — Tune the in-domain vocabulary size rather than assuming smaller
  is worse. *Strength:* weak (C4)
- **R4** — Report the speedup of a tokenizer swap with the hardware, batch
  size and padding it was measured under. *Strength:* not from this paper.
  It is what C3 lacks

## Bearing on the record

**[SOTA-247](../practices.d/SOTA-247.md)** (add a word to a frozen model from its own detokenized
representation). Not evidence for or against it: a different setting.
[SOTA-247](../practices.d/SOTA-247.md)'s summary says mean-embedding initialization "degrades the model"
on a frozen Llama2-7B. Here the same rule, followed by one MLM epoch and
fine-tuning, stays within 0.03–1.56 F1 of the original on BERT-base at full
vocabulary size and beats random rows everywhere. The two agree once the
condition is stated: the mean is a poor frozen embedding and a sound
starting point for training. [SOTA-247](../practices.d/SOTA-247.md)'s consensus note already qualifies
the claim with FVT's zero-shot XLM-R result from [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md). Its body
sentence "Mean-embedding initialization fails both" carries no such
condition and should say "on the frozen model".

**[SOTA-007](../practices.d/SOTA-007.md)** (BPE). Two sentences bear. "A tokeniser trained on one
distribution is systematically inefficient on another" is measured here:
an in-domain tokenizer shortens medical text by 32%, legal by 15% and news
by 11% (Table 1). And "The cheapest published route trains a model-specific
hypernetwork" is not right as worded. FVT has no training of its own: it is
cheaper, and with one epoch of in-domain MLM it nearly recovers the
original on an encoder. The hypernetwork ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)) is the best route
when nothing is trained afterwards. The sentence "cannot be revised without
further training at no cost" stands; this paper revises the tokenizer with
further training at small cost. That is evidence, on one 108M encoder.

**[SOTA-294](../practices.d/SOTA-294.md)** (fit the tokenizer to a narrow corpus). Adjacent, not support.
[SOTA-294](../practices.d/SOTA-294.md) trains from scratch on a narrow corpus. This paper adapts a
pretrained model, and its in-domain tokenizers are smaller than the
original by up to 75% at a cost under one point on two of three tasks. It
does not run the arm [SOTA-294](../practices.d/SOTA-294.md)'s `promote_when` asks for.

**[SOTA-293](../practices.d/SOTA-293.md)** (count embedding parameters). Consistent: the whole of
FVT's size reduction is embedding rows, 21% of BERT-base, and the paper
reports the all-in model size.

**[SOTA-033](../practices.d/SOTA-033.md)** (continued pretraining before fine-tuning). Adoption, not
evidence. The MLM epoch is kept on the strength of unreported preliminary
experiments.

**[SOTA-420](../practices.d/SOTA-420.md)** (distillation temperature). No bearing: the distillation
recipe is DistilBERT's and nothing in it is varied.

**[SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md)** (tying). No bearing. The output side is never discussed,
and the downstream tasks discard BERT's tied MLM head.

**[LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md), [LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md).** Both measure FVT zero-shot as a baseline,
where this paper always trains after it. Their FVT numbers are therefore
lower bounds on what the method gives in the setting it was designed for.

## Limitations

- One model (BERT-base cased), English, three tasks, one test set each
  (ADE's has 836 examples)
- Means of 3 runs with no standard deviation; most sub-point differences
  are uninterpretable
- The vocabulary overlap between the old and new tokenizers is not
  reported, so how many rows were averaged is unknown
- Whether the baseline received the in-domain MLM epoch is not stated
- The speedup measurement is undescribed: no hardware, batch size or
  padding scheme. LEDGAR averages exceed its 128-token cap under both
  tokenizers, so its speedup cannot come only from shorter inputs
- The only random-initialization baseline is PVT. No comparison with VIPI,
  with any similarity-based initializer, or with a frozen model
- The MLM stage is not ablated
- Of this note: no other version of the paper was compared, and the venue
  publication the later literature dates to 2022 was not seen

## Open questions

- How much of FVT's lead over random rows survives without the MLM epoch,
  and how much of the baseline gap does the MLM epoch itself explain?
- Does mean-of-pieces initialization followed by continued training hold
  on a decoder, where the output embedding must also be initialized and is
  used at inference?
- What is the measured latency at a fixed batch size and padding scheme?
- How does FVT compare at equal further training with the similarity-based
  initializers (arXiv 2112.06598, 2305.14481) and with a hypernetwork?
