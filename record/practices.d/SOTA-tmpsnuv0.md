---
status: Proposed
promote_when: >-
  A second group comparing transfer from a pretrained model in another
  language against training the same architecture from scratch, at equal
  target-language tokens, above 1B parameters or with a decoder evaluated
  downstream, with more than one pretraining run per arm; or the same
  comparison with the source model's pretraining charged (SOTA-tmp6y5ay),
  which would say whether training a source in order to transfer it ever
  pays. What would not count: a released model "initialized from" an English
  checkpoint with no from-scratch arm, which is adoption.
consensus: unreplicated
consensus_note: >-
  One paper in the record runs the from-scratch arm (LIT-tmpsyzd7). Its
  baseline, de Vries and Nissim's (2021) GPT-2 recycling, and the
  monolingual models it compares with (CamemBERT, GBERT) are not in the
  record. Starting a new-language model from an English checkpoint is
  common; that is adoption, and nobody in the record has run the comparison
  twice.
title: 'To build a base-size model for a language with little text, start from a pretrained model in another language with a new tokenizer and its inner weights copied, rather than training from scratch'
version: 1
tags:
- adaptation-and-tuning
- representation-and-encoding
- training-optimization
date: '2026-12-10'
source:
# LIT-tmpsyzd7 (WECHSEL) trains every arm for the same 65.5B target tokens:
# transfer with informed embeddings, transfer with random embeddings
# (TransInner), and the same architecture from scratch (FullRand), on two
# architectures and eight languages, plus a data-size sweep.
- LIT-tmpsyzd7
introduced_by:
# Transfer of an English model's inner layers to a new language predates
# WECHSEL (de Vries and Nissim 2021, Tran 2020; neither in the record).
# WECHSEL is the earliest work in the record that states it and the first,
# by its own account, to compare it with training from scratch.
- LIT-tmpsyzd7
extends:
# For the decoder the instruction depends on the informed initialization:
# with random embeddings, transfer ended behind training from scratch in two
# of four languages.
- SOTA-tmpbut5w
implementations:
- github.com/cpjku/wechsel
summary: >-
  At equal target-language tokens, a model started from an English
  checkpoint, given a target-language tokenizer, its inner weights copied and
  its new embeddings built from the old ones, beat the same architecture
  trained from scratch in all eight languages tested ([LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md)): by 2.4–4.6
  points of NLI/NER average on RoBERTa-base after 65.5B tokens, by 1–4% in
  GPT-2 perplexity, and by far more when target text is scarce (French GPT-2
  on 16 MiB: perplexity 78 against 281). The English pretraining is not
  charged. Base size, one pretraining run per arm, one group.
---
<!-- inactive-ok-file: SOTA-209, SOTA-438, SOTA-tmp6y5ay — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpsnuv0: To build a base-size model for a language with little text, start from a pretrained model in another language with a new tokenizer and its inner weights copied, rather than training from scratch

## What to do

When you need a monolingual model in a language and a pretrained model of
the size you want exists in another language:

1. Train a tokenizer on the target language.
2. Copy every non-embedding weight from the source model.
3. Build the new embedding matrix from the source model's embeddings rather
   than at random ([SOTA-tmpbut5w](SOTA-tmpbut5w.md)). For a decoder this step is not optional.
4. Train the whole model on target-language text.

Prefer this over training from scratch most strongly when target-language
text is scarce.

## Why

**Transfer beat training from scratch in every language, at the same
target tokens.** [LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md) trained every arm for 250k steps, 65.5B
target-language tokens, with the same hyperparameters. RoBERTa-base's NLI/NER
average at the end (Table 2), WECHSEL transfer against FullRand (same
architecture from scratch): French 86.65 against 82.29, German 85.76 against
81.92, Chinese 79.44 against 74.86, Swahili 81.22 against 78.84. GPT-2 small's
held-out perplexity at the end (Table 3): 19.71 against 20.47, 26.80 against
27.63, 51.97 against 52.98, 10.14 against 10.58. On four low-resource
languages with 0.1–0.4 GiB each (Table 4), best perplexity 111.72 against
149.46 (Sundanese), 16.43 against 19.53 (Scottish Gaelic), 34.33 against 42.82
(Uyghur) and 14.01 against 15.93 (Malagasy), with the best checkpoint chosen
on the reported held-out set for every arm alike.

**The less target text, the larger the gain.** French GPT-2 on 16, 64, 256 and
1024 MiB (Table 11): WECHSEL 78.33, 44.75, 31.63 and 24.66, from scratch
281.46, 83.43, 43.08 and 27.09. Monotone over four sizes, one language, single
runs. The paper's reading of the same trend across languages is confounded by
language, as its Appendix F says.

**For a decoder, the copied layers alone are not enough.** The TransInner
arm copies the same inner weights with random embeddings. On RoBERTa it also
ends above training from scratch in all four languages (86.04, 85.02, 78.49,
80.57), so for the encoder most of the gain is the inner layers. On GPT-2 it
ends *behind* training from scratch in German (27.76 against 27.63) and
Chinese (56.17 against 52.98). With the informed initialization the decoder
beat scratch in every language. That is why this practice extends
[SOTA-tmpbut5w](SOTA-tmpbut5w.md) rather than standing beside it.

## Conditions

**The source model's pretraining is free in every comparison.** The saving is
counted in target-language tokens. RoBERTa's and GPT-2's English pretraining
is not added, so this says "when such a checkpoint exists, start from it", not
that training an English model in order to transfer it beats training the
target model directly ([SOTA-tmp6y5ay](SOTA-tmp6y5ay.md)). The abstract's "up to 64x less training
effort" is that uncharged ratio, French only, at the checkpoint where NER ties
CamemBERT.

**Not at every checkpoint.** Chinese GPT-2 at 25k steps was behind training
from scratch, 71.02 against 69.29, and passed it only towards the end of
training. The more distant the language, the weaker the decoder's early lead.

**Base size, two architectures, single runs.** RoBERTa-base (125M) and GPT-2
small (117M), released in 2019. One pretraining run per arm; the RoBERTa
downstream scores average three fine-tuning seeds. Whether the gain over
scratch grows or shrinks with model size, or with a much longer target run, is
not measured.

**Two downstream tasks.** NLI and NER, as the authors' limitations say. The
GPT-2 evidence is perplexity only.

**Not the same claim as other checkpoint reuse.** [SOTA-438](SOTA-438.md) grows a pretrained
model wider and [SOTA-209](SOTA-209.md) turns a dense one into a mixture of experts; this
practice keeps the shape and changes the language. They share a premise, that
a checkpoint already paid for is a better start than noise, and none is
evidence for another. [SOTA-123](SOTA-123.md)'s advice to pretrain tiny specialized models from
scratch on the target data is about 90M models and instruction or reasoning
data in one language, not about a source in another language, and does not
contradict this.

## Source

Minixhofer, Paischer and Rekabsaz (2021), [LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md), read as [NOTE-tmpaudvv](../notes.d/NOTE-tmpaudvv.md).

## Known implementations

- github.com/cpjku/wechsel
