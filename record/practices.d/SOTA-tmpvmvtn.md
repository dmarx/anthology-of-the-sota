---
status: Deferred
promote_when: >-
  Tokenizers trained on the same noisy corpus at full and reduced character
  coverage, with the model trained on each, reporting the number of
  vocabulary entries spent on rare characters and a downstream or loss
  comparison at equal training. What would not count: another count of how
  many single characters a vocabulary contains, which is the observation
  already in hand and says nothing about whether the model is worse for it.
consensus: unassessed
consensus_note: >-
  Not assessed. One paper in the record reports the effect, in an appendix,
  as an artifact of its own tokenizers (LIT-tmpoinog).
title: 'When training a SentencePiece vocabulary on noisy web text, set character coverage below 100% so rare single characters do not take thousands of entries'
version: 1
tags:
- representation-and-encoding
- data-pipeline
date: '2026-12-10'
source:
# LIT-tmpoinog (FOCUS), Appendix A: about 10k of each 50k language-specific
# vocabulary went to emoji and single CJK characters at full coverage.
- LIT-tmpoinog
introduced_by:
# The same appendix: "one may wish to tune the character_coverage carefully".
# SentencePiece's documentation (Kudo and Richardson 2018, not in the record)
# already advises less than full coverage for languages with large character
# sets, so the advice is older than this paper; the record holds no copy.
- LIT-tmpoinog
implementations: []
summary: >-
  A SentencePiece-style trainer at full character coverage admits every
  character that appears in the corpus, even once. On noisy web text that is
  thousands of entries: about 10k of each 50k-token language-specific
  vocabulary in [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md) were emoji and single Chinese, Japanese and Korean
  characters that rarely occur in the target language, so the working
  vocabulary was nearer 40k. Nobody measured whether the model was worse for
  it. An observation, not an experiment.
---
<!-- inactive-ok-file: SOTA-294 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpvmvtn: When training a SentencePiece vocabulary on noisy web text, set character coverage below 100% so rare single characters do not take thousands of entries

## What to do

When you train a SentencePiece (or SentencePiece-compatible Unigram)
vocabulary on web-scraped text in a language with a small alphabet, set the
character coverage below 1.0, and check how many entries are single
characters before you train a model on it. Tune the value to the language:
a language written in a large character set needs more coverage than one
written in Latin script.

## Why

[LIT-tmpoinog](../literature.d/LIT-tmpoinog.md) trained 50k-token Unigram tokenizers for German, Arabic, Swahili
and other languages on CC100 text, with HuggingFace's tokenizers. Its Appendix
A reports that "roughly 10k tokens" of each vocabulary were emoji and single
Chinese, Japanese and Korean characters, an artifact of the
`character_coverage` parameter, "which defaults to 100%": a character enters
the vocabulary if it appears even once in the noisy training documents. Such
characters rarely occur in the target text, so the language-specific
vocabularies were about 10k tokens smaller in practice than their nominal
size. The authors' own advice is to tune the coverage "if a smaller model is
desired". FOCUS also filtered these tokens out of its fastText training with
a minimum count of 10, and initialized them from a normal distribution
instead.

## Conditions

**Nothing about quality is measured.** The paper counts the entries and does
not train a model at a lower coverage. Whether 10k nearly unused rows hurt
anything beyond the parameter count, or the effective vocabulary size, is not
known. Hence `Deferred`: probably right, and not yet worth asserting as more
than housekeeping.

**Check the default you actually have.** The paper attributes 100% to
SentencePiece's default. SentencePiece's own trainer documents 0.9995 as its
default, recommending 1.0 for languages with small character sets; the
record did not check which implementation's default FOCUS met. The
instruction is the same either way: know the value, and check the
vocabulary for single characters.

**It matters most when the vocabulary is the model.** At 50k tokens on a
278M encoder, 10k rows of 768 are about 7.7M parameters. In a small model, or
where the vocabulary size is itself the variable being studied ([SOTA-294](SOTA-294.md)),
the share is larger. A vocabulary chosen to be small is not as small as its
nominal size if a fifth of it is noise.

## Source

Dobler and de Melo (2023), [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md), Appendix A, read as [NOTE-tmp39oie](../notes.d/NOTE-tmp39oie.md).

## Known implementations

-
