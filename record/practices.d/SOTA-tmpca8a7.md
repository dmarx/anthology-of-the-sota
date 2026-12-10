---
status: Proposed
promote_when: >-
  A second group holding a vocabulary fixed and comparing its own
  segmentation with a token-minimizing one, at a model size above 1B and
  with more than one seed per arm, scored downstream, and finding the
  minimizing segmentation worse. What would not satisfy it: a comparison
  across tokenizers that differ in vocabulary as well as segmentation, or
  a measurement of token counts alone, which is the quantity at issue and
  not the outcome.
consensus: unreplicated
consensus_note: >-
  One group, 350M models, two vocabularies (BPE and Unigram) at three
  sizes, one training run per cell, with Wilcoxon tests over paired
  (vocabulary size, task) scores rather than seeds. Production tokenizers
  segment with their own algorithm by default, which is adoption, not
  evidence (DP-005). The same group's earlier work on segmentation of
  foreign vocabularies is not in the record.
title: 'Segment text with the method the vocabulary was built for, and do not re-segment it to minimize the token count'
version: 1
tags:
- representation-and-encoding
- signal-structure
date: '2026-12-10'
source:
# LIT-tmpgowld §E.1 (Figures 8 and 9, Table 11): a vocabulary held fixed,
# only its segmentation changed. Appendix F's random vocabularies point the
# same way.
- LIT-tmpgowld
introduced_by:
- LIT-tmpgowld
implementations: []
summary: >-
  Schmidt et al. (2024), [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md), §E.1. With a BPE vocabulary fixed,
  segmenting by fewest tokens instead of BPE's merges cut the corpus count
  by about 1% and lowered average accuracy over ten tasks from 49.0 to
  46.5 (p = 4.4e-5). On a Unigram vocabulary, against Unigram's likelihood
  segmentation, 49.0 fell to 43.6 (p = 2.9e-6). Greedy longest-prefix was
  level with BPE's merges. 350M models, single runs, one group.
---
<!-- inactive-ok-file: SOTA-470 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpca8a7: Segment text with the method the vocabulary was built for, and do not re-segment it to minimize the token count

## What to do

Encode text with the segmentation the vocabulary was trained with: BPE's
merges for a BPE vocabulary (greedy longest-prefix matching is an
acceptable substitute), Unigram's maximum-likelihood segmentation for a
Unigram vocabulary. Do not swap in a segmenter that finds the fewest
tokens the vocabulary allows to save sequence length. The saving is about
1% and the cost, at 350M, was several points of downstream accuracy.

## Why

**Fewer tokens from the same vocabulary did worse.** [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) trains
350M MPT models for about 200B Pile tokens at vocabularies of 32,768,
40,960 and 49,152, and in Appendix E.1 holds each vocabulary fixed while
changing only how text is segmented with it. On BPE's vocabulary (Figure
8, Table 11; token counts at 40,960): BPE's own merges average 49.0 over
ten multiple-choice tasks at 1.49B tokens, greedy longest-prefix 49.0 at
1.48B, and the shortest path (PathPiece's fewest-token segmentation)
46.5 at 1.47B. Merges against shortest path p = 4.4e-5, merges against
greedy p = 0.52. On Unigram's vocabulary (Figure 9): its likelihood
segmentation 49.0 at 1.77B, greedy 48.3 at 1.79B (p = 0.041), shortest
path 43.6 at 1.75B (p = 2.9e-6). About 1% fewer tokens cost 2.5 and 5.4
points. With randomly sampled vocabularies (Appendix F, one size) the
shortest path also lost to greedy in all three pairs, by 2.1 to 9.1
points.

This is the cleanest test in the paper of whether compression by itself
helps, and it says that at a fixed vocabulary it does not. Why the
fewest-token path hurts is not established: the paper points to
morphological alignment from one example sentence, and the note's
alternatives (rare intermediate tokens, inconsistency across contexts)
are untested.

## Conditions

- **350M, single runs.** The tests pair the 30 (vocabulary size, task)
  scores of two variants; the replicates are vocabulary sizes and tasks,
  not seeds. No larger model was trained with a swapped segmentation.
- **Matched in tokens, not bytes.** Every model sees about 200B tokens,
  so the segmentation that uses fewer tokens sees slightly more text. The
  confound favours the shortest path and it still lost.
- **HuggingFace's Unigram.** It compresses much worse than
  SentencePiece's (1.77B tokens against BPE's 1.49B), and the Unigram
  result may not transfer to the implementation most models use.
- **Greedy is not a free substitute for Unigram.** It was level with
  BPE's merges but 0.7 points below Unigram's likelihood, at p = 0.041.
- **English, ten easy-to-moderate tasks** at about 17 points above
  random. Compression changed by about 1%, so this says nothing about
  compression across a wide range, which is [SOTA-470](SOTA-470.md)'s subject at fixed
  construction.
- **Stochastic segmentation for regularization** (subword sampling,
  dropout over merges) is a different practice and is not tested here.

## Source

Schmidt et al. (2024), [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) — Tokenization Is More Than
Compression, Appendix E.1 and Appendix F. Read as [NOTE-tmpqduhd](../notes.d/NOTE-tmpqduhd.md).

## Known implementations

-
