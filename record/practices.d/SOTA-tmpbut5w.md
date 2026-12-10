---
status: Active
consensus: emerging
consensus_note: >-
  Three independent groups, each comparing an informed initialization of
  the new rows with a random one at equal further training, and all three
  find the same direction: Gee et al. with the mean of a token's pieces on
  BERT-base (LIT-tmpnfi8d), Minixhofer et al. with a similarity-weighted
  mean on RoBERTa-base and GPT-2 small (LIT-tmpsyzd7), Dobler and de Melo
  with a similarity-weighted mean anchored on shared tokens on XLM-R base
  (LIT-tmpoinog). A fourth paper (LIT-tmph0tqc) shares WECHSEL's first
  author and measures the heuristics against each other, not against
  random. All of it is at 278M parameters or fewer, every pretraining arm
  is one run, and only one of the three models is a decoder. Later work
  uses these heuristics as the baseline to beat, which is adoption
  (DP-005).
title: "When you change a model's tokenizer and will keep training it, initialize each new token's embedding from the old model's embeddings, not at random"
version: 2
history:
- version: 2
  date: '2026-12-10'
  note: >-
    Added the freezing condition from LIT-tmpsyzd7's §5.3 (do not freeze the
    copied layers after an informed initialization), filed as a refinement
    rather than a practice of its own, and pointed to the practices filed
    beside this one on replacing against extending a vocabulary, on
    transfer to a new language, on domain compression and on the
    hypernetwork route.
tags:
- representation-and-encoding
- adaptation-and-tuning
- model-stability
date: '2026-12-10'
source:
# LIT-tmpnfi8d (FVT) is the controlled mean-of-pieces against random-rows
# comparison, under short further training, and the primary source because
# mean-of-pieces is the default this practice names.
# LIT-tmpsyzd7 (WECHSEL) and LIT-tmpoinog (FOCUS) are the similarity-weighted
# initializers against random, under billions of tokens of further training,
# and give the decay of the gap with training.
# LIT-tmph0tqc (ZeTT) holds the only comparison of mean-of-pieces with a
# similarity-weighted mean (zero-shot), and the only decoder above 117M.
- LIT-tmpnfi8d
- LIT-tmpsyzd7
- LIT-tmpoinog
- LIT-tmph0tqc
introduced_by:
# The earliest statement in the record is WECHSEL (December 2021). Its
# predecessors, Tran's RAMEN (2020) and Samenko et al.'s VIPI (2021), which
# FVT simplifies, are not in the record.
- LIT-tmpsyzd7
implementations:
- github.com/cpjku/wechsel
- github.com/konstantinjdobler/focus
summary: >-
  When a trained model gets a new vocabulary and will then be trained
  further, give every token the old vocabulary also has its old row, and
  every new token a combination of old rows: the mean of the embeddings of
  the pieces the old tokenizer splits it into ([LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md)), or a
  similarity-weighted mean of related old tokens ([LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md), [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md)).
  Against random new rows at equal training it led in every comparison, by
  0.5–12 F1 after one in-domain epoch on BERT-base and by 8–18 points
  before training on RoBERTa, a lead that shrinks to about a point after
  12.8–65.5B tokens. No paper shows the similarity weighting beating the
  plain mean. All at 278M or below, one pretraining run per arm.
extended_by:
- SOTA-tmpcx10f
- SOTA-tmpsnuv0
---

<!-- inactive-ok-file: SOTA-247, SOTA-294, SOTA-469, SOTA-tmp3my0p, SOTA-tmpc3lqw, SOTA-tmpcx10f, SOTA-tmpsnuv0, SOTA-tmpuar2p — Proposed; named as the practices this one is distinguished from, with what the evidence does and does not show about each -->

# SOTA-tmpbut5w: When you change a model's tokenizer and will keep training it, initialize each new token's embedding from the old model's embeddings, not at random

## What to do

When you give a trained model a different tokenizer and then train it
further, whether to fit a domain, a language, or a smaller vocabulary:

1. **Copy every row the two vocabularies share.** A token present in both
   keeps its trained embedding.
2. **Build every new row from old rows.** The default is the simplest:
   split the new token with the *old* tokenizer and take the mean of those
   pieces' embeddings. A similarity-weighted mean of related old tokens,
   with the weights taken from static embeddings trained on target text, is
   an alternative with the same measured standing (below), and it costs a
   fastText run and, for WECHSEL, a bilingual dictionary.
3. **Do not draw the new rows at random**, and do not count on further
   training to make up the difference cheaply.
4. Then train the whole model on text tokenized the new way.

The mean of the pieces is the default because it needs nothing outside the
model and no comparison favours anything more elaborate once training
follows. It is not a claim that the mean is the best initialization; with no
training at all, it is not ([SOTA-247](SOTA-247.md), and the hypernetwork below).

## Why

**The mean of the pieces beats random rows wherever it was tested.**
[LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md) fitted in-domain tokenizers at 100%, 75%, 50% and 25% of
BERT-base cased's 28,996 tokens on three English tasks, gave each new token
the mean of its old pieces' embeddings (FVT) or a random row with shared
tokens copied (PVT), and then ran one epoch of in-domain MLM and fine-tuning
for both. FVT led in all 24 cells of Tables 2 and 3, means of three runs: at
T100 without distillation 90.77 against 82.57 F1 on ADE, 80.60 against
80.07 on LEDGAR and 87.87 against 84.53 on CoNLL03, and by up to 12.1 points
with distillation (ADE, T50). Against the original tokenizer it cost 0.03,
0.33 and 1.56 points at T100. The further training here is short, roughly
0.2–8M tokens per epoch by [NOTE-tmprjj66](../notes.d/NOTE-tmprjj66.md)'s arithmetic, which is why the gap
to random is so large.

**A similarity-weighted mean beats random rows too, and the gap decays
with training without closing.** [LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md) gave RoBERTa-base and GPT-2
small a 50k target-language tokenizer, copied the inner weights, and set
each new embedding to a softmax-weighted mean of the ten most similar
English token embeddings in aligned fastText space. Its baseline,
TransInner, copies the same inner weights and draws the embeddings at
random. Table 2, the RoBERTa NLI/NER average: at step 0, fine-tuned with no
continued pretraining, 82.59 against 65.21 in French, 80.08 against 61.87 in
German, 68.01 against 58.01 in Chinese, 67.33 against 59.56 in Swahili.
After 250k steps (65.5B tokens) the lead is 0.61, 0.74, 0.95 and 0.65. GPT-2
perplexity at 250k steps (Table 3) is 19.71 against 20.13, 26.80 against
27.76, 51.97 against 56.17 and 10.14 against 10.28. One pretraining run per
arm. [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md) (FOCUS) copied the tokens XLM-R base already had, 8k–19k
of a 50k vocabulary, and set the rest to a sparsemax-weighted mean of those
shared tokens' embeddings. Before any training its MLM loss was 4.0–8.2
against 21.9–25.5 for random (Table 4). After 12.8B tokens of further MLM
(Table 2) the XNLI average over German, Arabic and Swahili was 75.9 against
74.5 for random, and QA 75.6 against 74.2, though its random arm is
pretrained vectors in shuffled order with 20% more steps, a stronger
baseline than its name. Again one pretraining run per arm, and five
fine-tuning seeds.

**Nothing measured says the similarity weighting beats the plain mean.**
The only paper that runs both is [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md), and only with no further
training. On XLM-R with 50k language-specific tokenizers, XNLI over 13
languages (Table 1): FVT 68.4, FOCUS 68.6, against 63.3 for copying shared
tokens and drawing the rest at random, and 72.6 for the original
tokenizer. On four languages the hypernetwork never saw (Table 6) FVT and
FOCUS tie or swap order within a point. Neither FVT's paper nor FOCUS's
runs the other, and WECHSEL runs neither. So the similarity methods belong
in this practice as alternatives, not in its title: the instruction is
"from old rows, not random", and which old rows is not settled by any
comparison in the record.

**Why it should work.** The inner layers were trained to read vectors in the
old embedding space. A convex combination of old rows lands inside that
space, and a random row does not. FOCUS's Symbolic Overlap ablation is the
nearest thing to a test: anchored only on shared digits, punctuation and
whitespace, loss before training is still 8.1–10.7 against random's 22–25
([LIT-tmpoinog](../literature.d/LIT-tmpoinog.md), Table 4). No paper here isolates the mechanism further.

## Conditions

**The model has to be trained afterwards.** With no training a heuristic
initialization is a poor final embedding on a decoder. [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md) moved
Mistral-7B to GPT-2's tokenizer with FOCUS and its five-task English average
fell from 76.9 to 55.6, with 0.0 pass@1 on Python after a move to
StarCoder's tokenizer. For a frozen model see [SOTA-247](SOTA-247.md), whose finding
that mean-of-pieces initialization degrades a frozen Llama2-7B is about a
different setting from this one and does not contradict it.

**On a 7B decoder, 800M tokens did not close the gap.** In the same paper's
Table 2, FOCUS plus 819M tokens of continued training reached 68.7 against
76.8 for the original tokenizer with the same training, and 22.6 against
26.7 pass@1 on code. A hypernetwork trained for the base model, about 3.1B
tokens of its own training, reached 74.9 and 27.6 from the same budget.
There is no random arm on Mistral-7B, so this does not bear on "not at
random", but it does say a heuristic start plus a short run is not enough
on a large decoder. Each arm is one run with its learning rate picked from
five values.

**How much it buys depends on how long you train.** Under one in-domain
epoch the gap to random is up to 12 F1. After 12.8–65.5B tokens it is about
a point on downstream tasks and 1–8% in perplexity. The record holds no
measurement of where in between the curves meet, and FOCUS's claim that
its gain is larger with less compute is argued, not shown with a
short-training arm.

**Scale and architecture.** Every random-baseline comparison is at 278M
parameters or below: BERT-base (108M), RoBERTa-base (125M), XLM-R base
(278M), and GPT-2 small (117M), the only decoder. Whether the gap at the end
of training grows or shrinks with model size is not measured.

**The output side is untested.** BERT, RoBERTa, XLM-R and GPT-2 tie the
output layer to the input embedding, so initializing one sets the other,
and none of the three source papers discusses it. For an untied model, how
to initialize the new output rows is not covered here, and nothing here
bears on whether to tie ([SOTA-469](SOTA-469.md)).

**Replace, do not extend, if you are choosing.** FOCUS also tried adding
30k language-specific tokens to XLM-R's 250k, and with either
initialization it scored below keeping the original vocabulary on every
average (WikiANN 85.8 with FOCUS rows against 86.9, Tables 2 and 3). That
is one model and one run per arm, and it is about the vocabulary decision,
not the initialization one.

**Single runs.** No pretraining arm in any of the four papers is
repeated. The large early gaps are far outside any plausible seed noise;
the sub-point gaps after long training, including FOCUS's lead over
WECHSEL, are not.

**Do not freeze the copied layers at the start.** [LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md) trained a
German GPT-2 for 75k steps with and without its inner weights frozen for the
first 10% of steps, one run per arm (§5.3, Figure 4, read from the plot and
approximate). With random embeddings, freezing helped: about 49 against 54
perplexity at the end. With its informed initialization, freezing hurt early,
about 61 against 52 at 12.5k steps, and the two arms met by 75k, about 39
against 38.5. So with an informed start, train everything from the first step;
a frozen warm-up is a remedy for random rows. One language, one pair per
condition, figure only.

## What this does not say

It does not say the tokenizer swap is worth making. That depends on the
sequence-length saving, which [LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md) measures (ADE inputs 32% shorter)
and whose speedups none of these papers times in a described way. It does
not choose a vocabulary to train with; [SOTA-294](SOTA-294.md) fits one to a narrow corpus
for a model trained from scratch, which is a different decision. And it
does not make [SOTA-007](SOTA-007.md)'s tokenizer a free choice after the fact: the
revision costs further training, and on a large decoder the record has no
heuristic that recovers the original in under a billion tokens.

It also does not cover discarding the token interface altogether. Reusing a token model's trunk inside a byte-level model, with a new byte encoder and decoder and no vocabulary rows to carry over, is [SOTA-tmp3my0p](SOTA-tmp3my0p.md), whose one run kept much of Llama 3.1's MMLU and code scores and stayed below the donor on every task.

Practices filed beside this one take it further. Whether to replace a
multilingual vocabulary or extend it, the decision the condition above
touches, is [SOTA-tmpuar2p](SOTA-tmpuar2p.md). Starting a new-language model from a pretrained one
in another language, which depends on this initialization for a decoder, is
[SOTA-tmpsnuv0](SOTA-tmpsnuv0.md). Shrinking a domain encoder with a smaller fitted tokenizer,
which uses the mean of pieces as its transfer step, is [SOTA-tmpcx10f](SOTA-tmpcx10f.md). And when
nothing, or little, will be trained afterwards, [SOTA-tmpc3lqw](SOTA-tmpc3lqw.md)'s hypernetwork is
the measured alternative to these heuristics.

## Source

Gee et al. (2024), [LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md), read as [NOTE-tmprjj66](../notes.d/NOTE-tmprjj66.md).
Minixhofer et al. (2021), [LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md), read as [NOTE-tmpaudvv](../notes.d/NOTE-tmpaudvv.md).
Dobler and de Melo (2023), [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md), read as [NOTE-tmp39oie](../notes.d/NOTE-tmp39oie.md).
Minixhofer et al. (2024), [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md), read as [NOTE-tmpjemuv](../notes.d/NOTE-tmpjemuv.md).

## Known implementations

- github.com/cpjku/wechsel (WECHSEL)
- github.com/konstantinjdobler/focus (FOCUS)
