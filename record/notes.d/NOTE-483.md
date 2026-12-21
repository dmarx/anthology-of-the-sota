---
number: 483
status: Skimmed
formerly:
- NOTE-tmphrv4c
paper: 'LIT-930'
title: 'Preventing Verbatim Memorization in Language Models Gives a False Sense of Privacy'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for its definition of approximate memorization. It scores extraction two ways, exact match and BLEU above 0.75 against the true continuation (edit similarity as a second measure), finds significantly more approximate than exact memorization across GPT-Neo and GPT-3 sizes, and warns the BLEU threshold can both over- and under-count.
---
<!-- pattern-ok-file: retired-citations LIT-930, SOTA-500 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-483: Preventing Verbatim Memorization in Language Models Gives a False Sense of Privacy

**What was read.** The abstract, §3.3 (Measuring Approximate
Memorization), the caption of Figure 3 and the paragraph after it, the
captions of Figures 2 and 7, and Appendix C's headings and C.1–C.2 on how
BLEU and edit similarity were computed and why the threshold is 0.75. Read
as extracted text from the arXiv PDF; no figure was looked at as rendered,
so no rate is read off a plot. **Not read:** §1–3.2 beyond the abstract's
account (MemFree decoding's construction was glanced at, Bloom filter over
training n-grams), §4 (evading the filter: Copilot, GPT-3, PaLM) and §5
onward, and the rest of the appendices.

## Contribution

Not assessed in full. From the part read: an exact-match definition of
memorization undercounts it, measured by scoring the same generations
against a looser criterion, and a defense that guarantees no verbatim
memorization leaves the leak in place.

## Key insight

A filter on exact regurgitation can be perfect and still protect nothing,
because the model can emit the same content slightly altered.

## Assumptions

Not read beyond §3.3 and Appendix C.

## Key results

- **Figure 3** (caption and §3.3 text): with BLEU(g, s) > 0.75 as the
  binary criterion, "significantly more examples are approximately
  memorized … than are found to be exactly memorized by Carlini et al.
  (2022)", for undefended generation, over GPT-Neo and GPT-3 models of
  several sizes. No number was taken from the plot.
- **The threshold** (§3.3, Appendix C.2): chosen by qualitative inspection;
  "all examples that were above BLEU of 0.75 showed unambiguous
  memorization", and memorization was also seen below it. BLEU is NLTK's
  default (BLEU-1 to 4 averaged); edit similarity is length-normalised
  character-level Levenshtein (Appendix C.1).

## Claims

Not filled: this is a `Skimmed` note, and the claims table is for a `Read`
one.

## Method

Not read beyond the measurement: prefix-prompted extraction scored for
exact match and for BLEU and edit similarity against the true continuation.

## Concepts

- **Verbatim memorization** — a generation that exactly matches a
  substring of the training set.
- **Approximate memorization** — here, BLEU above 0.75 between the
  generation and the true continuation of the prompt.

## Connections

Extends Carlini et al. (2022)'s exact-match extraction measurement. The
Gemma reports ([LIT-871](../literature.d/LIT-871.md), [LIT-883](../literature.d/LIT-883.md), [LIT-868](../literature.d/LIT-868.md)) credit their approximate
criterion to this paper but use 10% edit distance instead.

## Recommendations

Not drawn from the part read beyond the one [SOTA-500](../practices.d/SOTA-500.md) already makes.

## Bearing on the record

- **Origin of [SOTA-500](../practices.d/SOTA-500.md)** (audit memorization with approximate as well
  as exact matches): it is that practice's `introduced_by`. It is a second
  measurement of the gap, on non-Google models (GPT-Neo, GPT-3), though
  the authors are mostly Google Research; a reading that takes the rates
  from Figure 3 could add it to the practice's evidence, which a `Skimmed`
  note cannot.
- It supports that practice's condition that the threshold is a choice:
  the authors say theirs "is inaccurate, potentially both over and under
  counting".

## Limitations

The authors caution that their approximate definition may not match a
human judge and could introduce significant false positives if used for a
defense.

## Open questions

- What are Figure 3's rates, and is the gap similar to Gemma's 1.5× or
  24×?
- Does §5 compare BLEU and edit similarity on the same outputs, which would
  bear on the 10% edit-distance threshold the Gemma audits use?
