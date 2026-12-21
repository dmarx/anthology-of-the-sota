---
number: 482
status: Skimmed
formerly:
- NOTE-tmphl3jn
paper: 'LIT-935'
title: 'Attention is Not Only a Weight: Analyzing Transformers with Vector Norms'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed through the BERT analysis. Reading an attention head by ‖α f(x)‖, with f the value and output projections, shows that the large weights BERT puts on [SEP], [CLS] and punctuation go with small transformed vectors (Spearman −0.69 between α and ‖f(x)‖ on [SEP]), so the most-attended tokens contribute little.
---
<!-- pattern-ok-file: retired-citations LIT-935, SOTA-495 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-482: Attention is Not Only a Weight: Analyzing Transformers with Vector Norms

**What was read.** The abstract, introduction, §2 (the attention mechanism
rewritten as a weighted sum of transformed vectors, Eqs. 1–4, and §2.3 on
the problem with weight-based analysis), §3 (the proposal), and §4 through
§4.3's setting and headline correlation (BERT; Table 2; Figures 3–5 by
caption only). Read as extracted text from the arXiv PDF (v2, 6 Oct 2020);
no figure was looked at as rendered. **Not read:** §5 (word alignment in a
transformer NMT system), Appendix A (whole multi-head attention) and the
other appendices, and the related-work and conclusion sections beyond a
glance.

## Contribution

Shows that an attention head's output is `Σ_j α_ij f(x_j)` with
`f(x) = (x W_V + b_V) W_O`, so the weights α are only one of two factors,
and proposes reading the norm of the weighted transformed vector instead.
Applied to BERT, this reverses a published reading: the tokens that take the
most weight contribute the least.

## Key insight

A large attention weight on a vector that is close to zero moves almost
nothing. The positions a head attends to most can be the ones it takes the
least from, and the weight alone cannot tell you which.

## Assumptions

- Analysis of a trained model's forward pass, BERT-base (cased) on the data
  of Clark et al. (2019), using their released code.
- Each head analysed separately; Appendix A (not read) is said to extend it
  to the multi-head output.

## Key results

- **Table 2** (Spearman ρ between α and ‖f(x)‖, by token category, over
  all heads): [CLS] −0.34 (17.4M vectors), [SEP] −0.69 (34.9M), comma and
  period −0.25 (182.8M), others −0.06 (1.94B). The weight and the norm
  cancel on special tokens and punctuation and not elsewhere.
- **§4.2, Figures 3–4**: under norm-based analysis BERT's attention to
  [SEP] is small, which the authors take as support for Clark et al.'s
  "no-op" interpretation; Figure 4 shows, per head, high average α on
  [SEP] matched by low ‖f(x)‖.
- **§4.3**: ‖f(x)‖ correlates with word frequency rank (ρ = 0.75); α does
  not (ρ = 0.06). The authors hypothesise BERT down-weights frequent,
  uninformative words through the norm of f(x).

## Claims

Not filled: this is a `Skimmed` note, and the claims table is for a `Read`
one.

## Method

Compute, for each head and each pair (i, j), α_ij, ‖f(x_j)‖ and
‖α_ij f(x_j)‖, and compare analyses by weight and by norm across token
categories and layers.

## Concepts

- **Weight-based analysis** — interpreting attention by α alone.
- **Norm-based analysis** — interpreting it by ‖α f(x)‖ (and ‖f(x)‖).
- **f(x)** — the transformed input vector, `(x W_V + b_V) W_O`: the value
  after the head's slice of the output projection, so what is actually
  written.

## Connections

Builds on Clark et al. (2019), whose weight-based findings on [SEP] it
re-examines. The framework paper ([LIT-893](../literature.d/LIT-893.md)) later recommends the same
reading weighted by ‖v‖ rather than ‖W_O v‖. The quantization study
[LIT-414](../literature.d/LIT-414.md) reaches the same premise, attention on [SEP] and punctuation with
small values, from the outlier side.

## Recommendations

- **R1** — When interpreting an attention head, report ‖α f(x)‖ (or at
  least ‖f(x)‖) alongside α. *Topic:* analysis-and-evaluation. *Status:*
  experimental. *Strength:* moderate on the part read, which is
  correlational. *Applies when:* drawing conclusions about which positions a
  head uses.

## Bearing on the record

- **Origin of [SOTA-495](../practices.d/SOTA-495.md)** (read attention weighted by value norms): it
  is that practice's `introduced_by`, the earliest statement, and its
  Table 2 is the first quantified form of the practice's premise in the
  record (−0.69 on [SEP]). It is also the record's paper for the
  "norm of what is written" variant the practice's Conditions contrast
  with ‖v‖.
- It does not test the reading against a causal intervention, which is what
  [SOTA-495](../practices.d/SOTA-495.md)'s `promote_when` asks for, so it does not meet that
  condition from what was read.

## Limitations

The analysis is correlational: no ablation or patching checks that norm-
based readings predict a head's effect better than weight-based ones, in
the sections read. One encoder model in §4.

## Open questions

- Does §5 or an appendix compare the two readings against any ground truth
  besides word alignment?
- Does Appendix A's multi-head extension change the [SEP] conclusion?
