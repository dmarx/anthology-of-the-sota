---
number: 552
status: Proposed
formerly:
- SOTA-tmphcpwb
promote_when: >-
  A natural-language comparison that enlarges the output vocabulary of a
  small model (under about 100M parameters) by changing the base tokenizer
  or the prediction target, with the input side held fixed, at two or more
  model sizes, with more than one seed per arm, finding it hurts the small
  model and not the larger one. What would not count: more synthetic-grammar
  curves, or another input-side result, which is what this practice says
  not to extrapolate from.
consensus: unreplicated
consensus_note: >-
  One group (LIT-872), one synthetic grammar, two model sizes, curves with
  no printed numbers. The paper's own natural-language test of the output
  side, multi-token prediction heads on a 260M-active MoE, found them
  neutral rather than harmful. SOTA-464's vocabulary-scaling fits point the
  same direction for a shared vocabulary, from a different group and a
  different kind of evidence.
title: "Do not enlarge a small model's output vocabulary on the strength of input-vocabulary gains"
version: 1
tags:
- representation-and-encoding
- tiny-models
- model-architecture
date: '2026-12-10'
source:
# LIT-872 (Over-Tokenized Transformer), §3.1 and Figure 2: n-gram input
# against n-gram output on a context-free grammar, at 85M and 2.4M.
- LIT-872
introduced_by:
- LIT-872
implementations: []
summary: >-
  Huang et al. (2025), [LIT-872](../literature.d/LIT-872.md). On a synthetic context-free grammar, 3-gram
  inputs raised a 2.4M GPT-2's generation accuracy (to about 0.86 from
  about 0.71) while 3-gram prediction targets lowered it (to about 0.54);
  at 85M both reached about 1.0 faster than the baseline. Read from Figure 2,
  approximate. The two sides of a vocabulary are different knobs, and a
  small model can gain from the input side and lose from the output side.
  The weakest evidence of any practice filed from this paper.
---
<!-- pattern-ok-file: retired-citations SOTA-464 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-552: Do not enlarge a small model's output vocabulary on the strength of input-vocabulary gains

## What to do

If a larger input vocabulary, such as hashed n-gram embeddings or a larger
tokenizer on the input side only, helps your small model, do not take that
as evidence that a larger output vocabulary will help it too. Grow the
input side on its own, and test the output side separately at the model
size you will train. The input side is a lookup that adds memory and no
per-token compute; the output side sets the prediction task.

## Why

**On a synthetic grammar the two sides went opposite ways at small
size.** [LIT-872](../literature.d/LIT-872.md) (§3.1, Appendix B.2) trains 12-layer GPT-2 models at width
768 (85M) and 128 (2.4M) on 20M sentences from a three-character
context-free grammar (cfg3f), and scores the share of generations the
grammar accepts. With the sequence still tokenized character by character,
it makes the input 3-gram tokens (a 27-entry input vocabulary) or the target
3-gram tokens (a 27-way head predicting the next three characters, of which
only the first is kept at inference). Figure 2 (right) prints no numbers;
read off the plot, approximately: at 2.4M the baseline ends near 0.71,
3-gram inputs near 0.86 and 3-gram targets near 0.54. At 85M all three
approach 1.0, the 3-gram arms sooner. The figure's legend labels only the
85M curves; the lower set is identified as the 2.4M models by the caption.

**A plain larger tokenizer also hurt the small model** (Figure 2, left),
which changes both sides at once and shortens the sequence: at 2.4M about
0.67 against 0.71, while at 85M it converged faster.

The paper's hypothesis is that a finer output vocabulary is a harder
prediction task, which an under-fitting small model cannot afford, while
a larger input vocabulary only adds capacity. It is a hypothesis.

## Conditions

- **Synthetic only, and the "vocabulary" is 27 entries.** The output arm
  predicts the joint of the next three characters, which is closer to
  multi-token prediction than to a larger natural-language vocabulary.
  The paper itself treats multi-token prediction as an approximation of
  enlarging the output vocabulary.
- **On natural language the output side was neutral, not harmful.** The
  paper's Table 5 adds a multi-token prediction head, or DeepSeek-V3's
  sequential version, to OLMoE-1.3B (260M active, 500B tokens): loss 2.556
  and 2.555 against 2.554, five-task average 0.508 and 0.511 against 0.510.
  At that size it neither helped nor hurt. [SOTA-162](SOTA-162.md) records this.
- **One run per arm, curves only**, from the paper that proposes enlarging
  the input side.
- **Consistent with, not evidence for, [SOTA-464](SOTA-464.md).** Tao et al.'s fits there
  give smaller models smaller optimal vocabularies, for a vocabulary shared
  by both sides. This practice says something narrower: that input-side
  gains do not transfer to the output side.

## Source

Huang et al. (2025), [LIT-872](../literature.d/LIT-872.md) — §3.1, Figure 2, Appendix B.2, Table 5.

## Known implementations

-
