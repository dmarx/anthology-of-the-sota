---
status: Proposed
promote_when: >-
  A second encoder or a decoder, specialized to medium- and low-resource
  languages by extension, by replacement and by keeping the vocabulary, each
  arm with the same further training and more than one pretraining run per
  arm. Filing Ebrahimi and Kann (2021), which FOCUS cites for the extension
  result on 30 languages, and reading it, would count toward the "do not
  extend" half if its arms are matched. What would not count: a paper that
  extends a vocabulary and reports a gain over the off-the-shelf model, since
  the comparison that matters is against the original vocabulary with the
  same further training.
consensus: unreplicated
consensus_note: >-
  One group in the record (Dobler and de Melo, LIT-tmpoinog). The paper says
  its extension result agrees with Ebrahimi and Kann (2021) on 30
  typologically diverse languages, and earlier work (Chau et al. 2020, Wang
  et al. 2020) proposed extension for mBERT; none of those is in the record,
  so the agreement is reported, not read.
title: 'To specialize a multilingual encoder to one medium- or low-resource language, do not extend its vocabulary; replace it with a language-specific one or keep it'
version: 1
tags:
- representation-and-encoding
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmpoinog (FOCUS) runs extension, replacement and the original
# vocabulary on XLM-R base with the same 12.8B tokens of further training.
- LIT-tmpoinog
introduced_by:
# FOCUS states the replace-not-extend instruction in its own discussion. The
# extension finding it credits to Ebrahimi and Kann (2021), not in the record.
- LIT-tmpoinog
implementations:
- github.com/konstantinjdobler/focus
summary: >-
  Adding a language's own tokens to a multilingual vocabulary looks like the
  conservative choice and measured worst. On XLM-R base with 12.8B tokens of
  further training per arm ([LIT-tmpoinog](../literature.d/LIT-tmpoinog.md)), appending 30k target-language tokens
  scored below keeping the original vocabulary on every task average, with
  either initialization (WikiANN 85.8 and 85.6 against 86.9). Replacing the
  vocabulary with a 50k language-specific one, initialized from the old
  embeddings, matched or beat keeping it by up to a point and made the model
  55% smaller, and lost 0.6 on German XNLI. One model, one pretraining run
  per arm.
---
<!-- inactive-ok-file: SOTA-247, SOTA-tmpvmvtn — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpuar2p: To specialize a multilingual encoder to one medium- or low-resource language, do not extend its vocabulary; replace it with a language-specific one or keep it

## What to do

When a multilingual encoder is to be specialized to one language with
continued pretraining on that language's text:

1. **Do not append target-language tokens to the multilingual vocabulary.**
2. **Either keep the original vocabulary**, the safe default for a
   high-resource language,
3. **or replace it** with a vocabulary trained on the target language, of
   about 50k tokens, initializing the new rows from the old embeddings
   ([SOTA-tmpbut5w](SOTA-tmpbut5w.md)) and then training. That matched or beat keeping it for the
   medium- and low-resource languages tested, and it makes the model much
   smaller.

## Why

**Extension lost to keeping the vocabulary on every average.** [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md)
gave XLM-R base (278M) three treatments with the same continued masked-language
pretraining, 12.8B tokens on CC100 text of the target language, and fine-tuned
each with five seeds. Extension added the top 30k tokens of a language-specific
tokenizer to XLM-R's 250k, initialized at random or by FOCUS. Averaged over
German, Arabic and Swahili (Tables 2, 3):

| | XNLI | QA | WikiANN | GermEval / MasakhaNER (4 languages) |
|---|--:|--:|--:|--:|
| original vocabulary | 75.5 | 75.0 | 86.9 | 88.3 |
| extended, random rows | 74.9 | 74.6 | 85.6 | 87.5 |
| extended, FOCUS rows | 75.2 | 74.7 | 85.8 | 87.9 |
| replaced, FOCUS rows | 75.9 | 75.6 | 87.1 | 88.4 |

Every extended average is below the original vocabulary's, under both
initializations and three task families. The paper attributes the weak effect
of initialization under extension to the small share of a 280k vocabulary that
is new.

**Replacement at least matched keeping, outside German.** With FOCUS rows,
replacement led the original vocabulary on Arabic XNLI by 1.4, Swahili XNLI by
0.5, Arabic WikiANN by 0.8, Hausa NER by 0.4 and isiXhosa by 0.2, tied on
Swahili WikiANN, and lost German XNLI by 0.6. Many of these gaps are inside one
fine-tuning standard deviation. What replacement buys without doubt is size:
278M to 124M parameters by count, because a 250k × 768 embedding is most of
XLM-R base.

## Conditions

**One model, one run per arm.** XLM-R base only, a masked-language encoder.
The five seeds are fine-tuning seeds; no pretraining run is reported as
repeated. The "do not extend" half is the better supported, consistent across
every average; the "replace rather than keep" half is weak.

**There are per-language exceptions to extension losing.** On Swahili TyDiQA
the extended vocabulary scored 77.0 (FOCUS) and 76.3 (random) against 75.8 for
the original and 76.5 for replacement. Extension lost on the averages, not in
every cell.

**For a high-resource language, keep the vocabulary.** German, the one
high-resource language, gained nothing from replacement on XNLI or WikiANN.

**The continued pretraining is doing most of the work.** Against the
off-the-shelf model, continued pretraining with the original vocabulary alone
raised XNLI from 74.2 to 75.5 and NER from 87.1 to 88.3 (Tables 2, 3), larger
than any vocabulary effect here. The comparison above holds that training
fixed.

**The replaced vocabulary is smaller than it looks.** About 10k of each 50k
vocabulary went to single characters that rarely occur ([SOTA-tmpvmvtn](SOTA-tmpvmvtn.md)), so
the working vocabulary is nearer 40k. The "40% faster" training the paper
reports is against the extended 273k vocabulary, one timing, not against the
original.

**Not a decoder, and not a frozen model.** Adding a few words to a frozen
decoder is a different problem ([SOTA-247](SOTA-247.md)), and nothing here bears on it.

## Source

Dobler and de Melo (2023), [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md), read as [NOTE-tmp39oie](../notes.d/NOTE-tmp39oie.md).

## Known implementations

- github.com/konstantinjdobler/focus
