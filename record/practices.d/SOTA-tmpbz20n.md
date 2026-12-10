---
status: Proposed
promote_when: >-
  A second group training models under tokenizers that differ in
  construction, at matched compute rather than matched tokens, with seeds,
  and finding that corpus token count or Rényi efficiency fails to rank
  them by downstream score, or a controlled test in which compression is
  varied alone and downstream accuracy does not follow it. What would not
  satisfy it: another correlation across tokenizers that differ in several
  stages at once, which is what this paper already has, or a result in
  bits per byte, which carries its own tokenizer offset (SOTA-468).
consensus: unreplicated
consensus_note: >-
  One group, 54 models at 350M, single runs. Others found the opposite:
  Goldman et al. (2024) report token count correlated with downstream
  performance when BPE's training data is varied, and Zouhar et al.
  (2023) proposed Rényi efficiency as a predictor. Neither is in the
  record, so the disagreement is reported rather than weighed. LIT-881
  makes the parallel case for bits per byte, from another group.
title: 'Do not choose between tokenizers by corpus token count or Rényi efficiency; train models on them and compare downstream'
version: 1
tags:
- analysis-and-evaluation
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-tmpgowld §5.3, Table 2 and Table 11 (the 54-point correlations) and
# §E.1 (a fixed vocabulary where fewer tokens scored worse). Table 14 shows
# a 350M ranking moving at 1.3B.
- LIT-tmpgowld
introduced_by:
- LIT-tmpgowld
implementations: []
summary: >-
  Schmidt et al. (2024), [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md). Across 54 models of 350M trained
  under 18 tokenizer variants, corpus token count correlated with average
  downstream accuracy at r = +0.241, the wrong sign for "fewer tokens is
  better", and Rényi efficiency at the recommended α = 2.5 at r = −0.151.
  The five best variants were statistically level. Intrinsic tokenizer
  metrics did not rank tokenizers; trained models did. Single runs, one
  group, confounded points.
---
<!-- inactive-ok-file: SOTA-468, SOTA-470, SOTA-tmpawo4b, SOTA-tmpca8a7 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpbz20n: Do not choose between tokenizers by corpus token count or Rényi efficiency; train models on them and compare downstream

## What to do

When choosing among tokenizers that differ in algorithm, initial
vocabulary, pre-tokenization or segmentation, do not rank them by how
few tokens they produce on a corpus (corpus token count, fertility,
compression) or by Rényi efficiency. Train small models under the
candidates and compare downstream scores, measured on more than one
task. Token count is still the right quantity for what it is, the
sequence-length cost; it is not a measure of the tokenizer's quality.

This sits beside [SOTA-468](SOTA-468.md), which rules out bits per byte for the same
job, and beside [SOTA-470](SOTA-470.md), whose optimum is over compression with the
tokenizer's construction held fixed; neither of them compares
tokenizers of different construction by an intrinsic metric.

## Why

**Across 54 models the intrinsic metrics did not track accuracy.**
[LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) trains a 350M MPT model for about 200B Pile tokens under 18
tokenizer variants at three vocabulary sizes, one run each, and scores
ten 5-shot multiple-choice tasks. Corpus token count ranges from 1.25B to
2.33B and correlates with average accuracy at Pearson r = +0.241 (Table
2): more tokens went with slightly higher accuracy. Rényi efficiency, an
entropy measure of how evenly a tokenizer uses its vocabulary that
Zouhar et al. proposed as a predictor of downstream quality, correlates
at −0.221 to −0.141 for α from 1.5 to 3.5, −0.151 at the recommended
2.5. The two metrics correlate with each other at −0.891, so they are
largely one signal. The five best variants (PathPieceL on a BPE
vocabulary 49.4, Unigram 49.0, BPE 49.0, BPE with greedy segmentation
49.0, WordPiece 48.8) are not significantly different, at token counts
that differ widely.

**Where token count is the only thing that changes, fewer was worse.**
In Appendix E.1 the same vocabulary segmented by fewest tokens used about
1% fewer tokens and scored 2.5 points lower on BPE's vocabulary and 5.4
on Unigram's (p = 4.4e-5 and 2.9e-6; [SOTA-tmpca8a7](SOTA-tmpca8a7.md)). So the failure is
not only that the 54-point correlation is noisy.

**A ranking at one scale may not hold at another.** PathPieceL on a BPE
vocabulary, first on the 350M average, was fifth of six at 1.3B, 3.9
points behind BPE, and last of four at 2.4B (Table 14, 40,960 only,
single runs, no tests). So the downstream comparison this practice asks
for should be run at more than one size if the choice matters.

## Conditions

- **Confounded points.** The 54 models differ in two or three stages at
  once, which the authors state (§5.3). The correlation is evidence that
  token count does not suffice, not that it is irrelevant. [LIT-879](../literature.d/LIT-879.md) varies
  compression at fixed construction and finds it matters, with an
  optimum near four bytes per token ([SOTA-470](SOTA-470.md)).
- **Matched tokens, not bytes.** Each model sees about 200B tokens, so a
  tokenizer producing 1.8 times as many tokens sees about 1.8 times less
  text and spends more compute per byte. Part of the positive sign may be
  that compute.
- **350M, about 570 tokens per parameter**, far past compute-optimal, on
  English, with ten easy-to-moderate tasks about 17 points above random.
- **The tests have power only for gaps of about a point.** "Level" here
  means not distinguishable at that resolution.

Comparing tokenizers by training on each is cheaper if the corpus is stored as text and tokenized in the loader, which [SOTA-tmpawo4b](SOTA-tmpawo4b.md) files `Deferred` from OpenELM's statement of it, with no measurement of its cost.

## Source

Schmidt et al. (2024), [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) — Tokenization Is More Than
Compression, §5.2–5.3, Tables 2, 10, 11 and 14, Appendix E.1. Read as
[NOTE-tmpqduhd](../notes.d/NOTE-tmpqduhd.md).

## Known implementations

-
