---
number: 572
status: Proposed
formerly:
- SOTA-tmplsq0e
promote_when: >-
  A second group building vocabularies with a top-down (pruning) method
  from a BPE initial vocabulary and from an n-gram one, at the same final
  size, training models above 1B on each with more than one seed, and
  finding the BPE-seeded vocabulary better downstream. What would not
  satisfy it: another comparison at 350M with single runs, or one in which
  the pruned vocabulary is not compared with plain BPE at the same size,
  since a top-down method that only matches BPE gives no reason to prune.
consensus: unreplicated
consensus_note: >-
  One group, two top-down methods (PathPiece and SaGe), 350M models at
  three vocabulary sizes, single runs, Wilcoxon tests over paired
  (vocabulary size, task) scores. Significant for PathPiece, same order
  and partly not significant for SaGe. At 1.3B and 2.4B the BPE-seeded
  PathPiece fell behind plain BPE.
title: 'When building a vocabulary top-down by pruning, start from a large BPE vocabulary rather than the most frequent n-grams'
short_label: "Prune down from BPE"
version: 1
tags:
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-909 §6.3 (initial vocabularies for PathPieceL and SaGe), Figure 5
# (overlap with BPE), Appendix F (against random count-weighted samples)
# and Table 14 (larger models).
- LIT-909
introduced_by:
- LIT-909
implementations: []
summary: >-
  Schmidt et al. (2024), [LIT-909](../literature.d/LIT-909.md), §6.3. Pruned from a 262,144-token
  initial vocabulary to 32K–49K, PathPiece scored 49.4 averaged over ten
  tasks from a BPE start, 48.0 from Unigram and 44.7 from frequent
  n-grams (p ≤ 0.01). SaGe gave the same order with smaller, partly
  non-significant gaps. 350M, single runs. The pruned vocabulary was level
  with plain BPE, not better.
---

# SOTA-572: When building a vocabulary top-down by pruning, start from a large BPE vocabulary rather than the most frequent n-grams

## What to do

If you build a vocabulary by starting large and pruning (PathPiece, SaGe
or a Unigram-style method), seed it with a large BPE vocabulary, not with
the most frequent byte n-grams of the corpus. Before choosing a top-down
method at all, compare it with plain BPE at the target size: in the one
test, the BPE-seeded result was level with BPE at 350M and behind it at
1.3B.

## Why

**The seed decided more than the pruning.** [LIT-909](../literature.d/LIT-909.md) builds
vocabularies of 32,768, 40,960 and 49,152 by pruning a 262,144-token
initial vocabulary made of the most frequent n-grams or trained by BPE
or Unigram, trains a 350M model on each, and averages ten 5-shot
multiple-choice tasks (§6.3). For PathPiece with longest-token
tie-breaking: from BPE 49.4, from Unigram 48.0, from n-grams 44.7; BPE is
better than both at p ≤ 0.01. For SaGe: from BPE 48.6, from n-grams
48.0, from Unigram 47.7, the same leader, with the last pair not
significantly different. The 4.7-point spread for PathPiece is larger
than the whole spread of the paper's top five tokenizers (48.8–49.4).

**A BPE seed mostly gives back BPE.** At 40,960 PathPiece's BPE-seeded
vocabulary overlaps BPE's own considerably, while SaGe's is more distinct
(Figure 5). Against a control that samples the final vocabulary from the
same initial one in proportion to token counts (Appendix F, 40,960 only),
BPE-seeded PathPiece won, 49.37 against 46.46 (p = 0.0137), and SaGe did
not significantly (49.15 against 48.60, p = 0.0645). So much of what a
pruning method contributes, here, is inherited from its seed.

## Conditions

- **Level with BPE at 350M, behind it above.** BPE-seeded PathPiece's
  49.4 is statistically level with BPE's 49.0 (Table 10). At 1.3B it
  scored 49.2 against BPE's 53.1, fifth of six, and at 2.4B 52.7, last of
  four (Table 14, 40,960 only, single runs, no tests). The authors read
  this as noise among a top group; the 3.9-point gap is larger than the
  350M spread. This practice ranks seeds for a top-down method; it gives
  no reason to prefer a top-down method to BPE.
- **350M, single runs, English, matched tokens.** The tests pair
  vocabulary sizes and tasks, not seeds.
- **HuggingFace's Unigram** seeds itself from n-grams sorted by count
  times length, and its vocabulary compresses worse than SentencePiece's.
  Unigram itself was not re-seeded here; only PathPiece and SaGe were.

## Source

Schmidt et al. (2024), [LIT-909](../literature.d/LIT-909.md) — Tokenization Is More Than
Compression, §6.3, Figure 5, Tables 10 and 14, Appendix F. Read as
[NOTE-495](../notes.d/NOTE-495.md).

## Known implementations

-
