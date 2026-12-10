---
status: Proposed
promote_when: >-
  A study that reads the same heads both ways, raw and value-weighted, and
  scores each reading against a causal test (ablating or patching the
  attended positions, or predicting a head's effect on the logits), over
  many heads and more than one model, and finds the value-weighted reading
  agrees with the causal test more often. What would NOT meet it: another
  paper showing value-weighted figures, or another observation that
  heads park attention on positions with small values, which is the premise
  already held twice and not a test of the reading.
consensus: emerging
consensus_note: >-
  Two groups in the record observed the premise independently: heads put
  most of their mass on default positions whose values are small
  (LIT-tmp5kwmu in toy attention-only models, LIT-414 in BERT-base and
  ViT). Kobayashi et al. (LIT-tmptqal7) proposed norm-weighting first,
  in 2020, and the framework paper says it reached the idea
  independently; the earlier paper is skimmed (§2–4.3, NOTE-tmphl3jn),
  not read in full, and its Table 2 correlation is the premise's only count. IOI (LIT-tmpoviwl) shows
  value-weighted patterns in its figures without comment. That is uptake
  of a reading tool, not a comparison of it with raw attention, which
  nobody in the record has run (DP-005). Read as of 2026-12.
title: "Read an attention pattern weighted by the norm of each source position's value vector, so positions a head parks on do not look like attention to their content"
version: 1
tags:
- analysis-and-evaluation
- attention-techniques
date: '2026-12-10'
source:
# LIT-tmp5kwmu (A Mathematical Framework for Transformer Circuits) states
# the instruction and the reason: heads rest on default positions whose
# values are small. LIT-414 (Quantizable Transformers), a second group,
# shows the premise in BERT-base and ViT with attention, values and their
# product plotted side by side.
- LIT-tmp5kwmu
- LIT-414
introduced_by:
# Kobayashi et al. (2020) proposed it before the framework paper (2021),
# weighting by the norm after the output projection; see Conditions.
- LIT-tmptqal7
implementations: []
summary: >-
  Elhage et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), with Bondarenko et al. (2023),
  [LIT-414](../literature.d/LIT-414.md). Heads with nothing to do park their attention on a default
  position (the first token, a separator, punctuation, a background patch),
  and the value vector there is small, so most of the raw pattern's mass
  moves almost nothing. Scaling each source position's weight by the norm
  of its value vector shows what the head moves rather than where its
  softmax mass went. Two groups saw the premise, in figures and without
  counts; nobody has compared the two readings against a causal test.
---
<!-- inactive-ok-file: LIT-tmptqal7, NOTE-tmphl3jn, THEORY-117 — Deferred/Proposed/Skimmed; cited as related work, its status noted where it bears -->

# SOTA-tmp3qq5b: Read an attention pattern weighted by the norm of each source position's value vector, so positions a head parks on do not look like attention to their content

## What to do

When you inspect a head's attention pattern to say what it does, read the
**value-weighted pattern** beside or instead of the raw one: the weight
`A[i, j]` from destination `i` to source `j`, multiplied by `‖v_j‖`, the
norm of the head's value vector at the source position. It is "how big a
vector is moved from each position", in the framework paper's words. Say which of the two your figure shows.

Use it in particular before calling a position important because a head
attends to it heavily. A first token, a separator, a period or a
background patch that takes most of the mass and has a small value is a
place the head rests, not something it reads.

## Why

**It was first proposed to correct readings of BERT.** Kobayashi et al.
([LIT-tmptqal7](../literature.d/LIT-tmptqal7.md), §3) proposed reading ‖α_ij f(x_j)‖ instead of α_ij, with
f(x) the value projection followed by the output projection, because an
attention weight is only one of the two factors in what a head outputs.
In BERT they found the large weights on [SEP] go with small ‖f(x)‖, and
α and ‖f(x)‖ negatively correlated on [CLS], [SEP], periods and commas
(§4.2), so the tokens weight-based studies had called most attended
contribute little. Their Table 2 puts numbers on it: the Spearman
correlation between α and ‖f(x)‖ is −0.69 on [SEP], −0.34 on [CLS], −0.25
on commas and periods, and −0.06 on other tokens ([NOTE-tmphl3jn](../notes.d/NOTE-tmphl3jn.md)). That
correlation is a count of the premise, not the causal test `promote_when`
asks for.

**Heads rest on default positions, and the values there are small.** The
framework paper ([LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), in the two-layer section, beside its
attention diagrams) reports that "attention heads will sometimes use certain tokens
as a kind of default or resting position when there isn't a token that
matches what they're looking for; the value vector at these default
positions will be small, and so the value weighted pattern is more
informative". Its induction heads are the worked case: when the present
token has no earlier copy, they attend to the special first token "and do
nothing". The paper says it mirrors others in finding heads that use
punctuation or special tokens as a default, and found scaling by value
magnitude "very helpful for clarifying this". Its interactive views of
the two-layer model's heads are value-weighted; one figure of a single
induction head is raw.

**A second group saw the same thing in other models.** Bondarenko et al.
([LIT-414](../literature.d/LIT-414.md), "Outlier analysis" and Figure 2) traced activation outliers in BERT-base to one
head that "assigns almost all of its probability mass to [SEP] tokens, and
other less informative tokens like dots/commas, while these tokens also
have small values in V", so the product of attention and values is small
and the head performs a soft no-update. Their ViT analysis (Figure 3)
finds the next layer's head putting most of its mass on uninformative
background patches whose values have "a distinctly smaller magnitude"
than other patches'. They plot attention, values and the product side by
side, which is the value-weighted reading under another name, and arrived
at it to explain quantization outliers rather than to interpret heads.

**So the raw pattern overstates.** If a head puts 0.9 of its mass on a
position whose value is near zero, the raw pattern says that position is
what the head is about, and the head's output says it is about the other
0.1. This is the same behaviour [THEORY-019](../theory.d/THEORY-019.md) explains as softmax mass with
nowhere to go, seen from the reading side.

## Conditions

**Nobody has tested the reading.** Both sources show figures. Neither
counts how often raw and value-weighted patterns lead to different
conclusions about a head, and neither checks either reading against an
ablation. The instruction rests on an observation about where small values
sit, made in two groups and three kinds of model (a toy two-layer
attention-only transformer, BERT-base, ViT), and on the argument
above.

**It shows what is moved, not what the position does to the softmax.** A
resting position with a small value still sits in the softmax denominator.
Removing it changes every other weight, which is why evicting sink tokens
breaks a model ([THEORY-019](../theory.d/THEORY-019.md)) even though value-weighting would draw them
faint. Do not use a value-weighted pattern to decide which positions can be
dropped from a cache or masked; [SOTA-tmp0ej5l](SOTA-tmp0ej5l.md) is the practice that keeps
sink positions out of eviction. Whether a separator carries content or only
receives idle attention is the open question of [THEORY-117](../theory.d/THEORY-117.md), and a
value-norm measurement on decoder separators is one of the results that
would settle it.

**Which norm.** The head writes `W_O v` into the residual stream. The
framework paper's definition scales by `‖v_j‖`; Kobayashi et al.'s scales
by the norm of what is written, after `W_O` and with the value bias
([LIT-tmptqal7](../literature.d/LIT-tmptqal7.md), Eq. 4). The two norms need not agree, and no paper in the
record compares them. A small value norm also says nothing about direction: a small vector
aimed at a feature a later layer reads closely may still matter.

**Layer norm sits outside it.** In a model with layer norm before
attention, value norms at different positions are taken after a
per-position rescaling; the framework paper's models fold layer norm into
the weights "up to a variable scaling" and the paper does not say how its
figures treat it.

## Source

Elhage, Nanda, Olsson et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), read as [NOTE-tmpv5q8o](../notes.d/NOTE-tmpv5q8o.md).
Bondarenko, Nagel and Blankevoort (2023), [LIT-414](../literature.d/LIT-414.md).

## Known implementations

-
