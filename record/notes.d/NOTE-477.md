---
number: 477
status: Skimmed
formerly:
- NOTE-tmpcayz6
paper: LIT-414
title: 'Quantizable Transformers: Removing Outliers by Helping Attention Heads Do Nothing'
version: 1
date: '2026-12-10'
summary: >-
  A skim of the outlier analysis only. In BERT-base fine-tuned on MNLI,
  over 97% of the FFN-output outliers in layers 10 and 11 sit at delimiter
  tokens, and the head behind the main outlier dimension puts almost all
  its attention on [SEP], periods and commas, whose value vectors are
  small, so the head makes a near no-op update. ViT-S/16 shows the same
  pattern on background patches. Figures were described, not measured.
---
<!-- pattern-ok-file: retired-citations SOTA-495, THEORY-117 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-477: Quantizable Transformers: Removing Outliers by Helping Attention Heads Do Nothing

**What was read.** The abstract and the section "Outlier analysis" (BERT
and ViT, through the stated hypothesis), from text extracted from the arXiv
PDF (v2), while checking one premise for a practice on reading attention
patterns ([SOTA-495](../practices.d/SOTA-495.md)). Figures 1–3 were read only through their
captions and the prose that describes them; no figure was rendered. The
methods (clipped softmax, gated attention) were seen only as far as the
definition of the clipped softmax. The experiments, tables, ablations and
appendices were **not read**; the numbers on [LIT-414](../literature.d/LIT-414.md) come from whoever
filed it, not from this reading.

## Contribution

Not assessed from this reading beyond the diagnosis: activation outliers in
BERT and ViT are traced to attention heads that learn a no-op by parking
attention on low-information tokens with small values.

## Key insight

A head that does not want to update a token's representation puts its
softmax mass on a fixed, common, low-information token (a delimiter in
text, a background patch in images) and learns a small value there, so
attention × value is near zero. Getting the softmax that close to one-hot
needs a large dynamic range in its input, which the paper links to the
outliers.

## Assumptions

Not read.

## Key results

From "Outlier analysis" only:

- **Where outliers sit.** BERT-base-uncased fine-tuned on MNLI, MNLI-m
  validation set, FFN outputs of layers 10 and 11 (1-based): outliers (above
  6 standard deviations from the tensor mean) occur in only a few hidden
  dimensions, and "the majority of outliers (> 97%) correlate with the
  position of delimiter tokens – [SEP], '.', and ','" (Figure 1).
- **The head behind them.** Dimension 180, the one with the most outliers
  in both layers, belongs to head 3 (d_head = 64, 12 heads). Its common
  pattern "assigns almost all of its probability mass to [SEP] tokens, and
  other less informative tokens like dots/commas, while these tokens also
  have small values in V", giving a small product and "a (soft) no-update"
  (Figure 2a). In other sequences part of the mass goes elsewhere, which the
  authors call a soft selective update (Figures 2b, 2c). Figure 2 plots
  attention probabilities, values and their product side by side.
- **ViT.** In ViT-S/16 (22M parameters) on an ImageNet validation image,
  outliers at layer 11 fall on uninformative background patches; head 1 of
  layer 12 puts most of its attention on the same patches; and those patches
  have "a distinctly smaller magnitude of values" on average than the others
  (Figure 3). The authors say the values are not as close to zero as in BERT.
  One image is shown in the main text; more are said to be in Appendix A.2,
  not read.
- **Hypothesis.** To not update a token, heads put most of their mass on a
  fixed set of low-information tokens "that can be learned to have a small
  value function output"; making the softmax output near zero elsewhere
  needs a large input dynamic range, infinite in the limit.

## Claims

Not filled: this note is `Skimmed`.

## Method

Not read beyond the clipped softmax's definition: the softmax output is
stretched to (γ, ζ) and clipped back to (0, 1), so exact 0 and 1 are
reachable from finite inputs, and clipped entries pass no gradient.

## Concepts

- **No-op / no-update** — a head's update to a token's residual that is
  near zero because its attention lands on tokens with small values.
- **Outlier** — an activation more than 6 standard deviations from the
  mean of its tensor (a definition the paper takes from earlier work by its first author).

## Connections

The paper places the no-op reading in line with Clark et al. and Kovaleva
et al. on BERT attending to delimiters. The rest of its related work was not
read.

## Recommendations

None drawn from this reading.

## Bearing on the record

- **[SOTA-495](../practices.d/SOTA-495.md)** (read attention patterns weighted by value norm) cites
  this section as the second group to observe its premise: heavy attention
  on positions with small values, in BERT-base and ViT, shown in figures.
  It is evidence for the premise, not a test of the reading; the paper does
  not compare raw with value-weighted patterns, and no counts are given for
  how many heads behave this way.
- **[THEORY-117](../theory.d/THEORY-117.md)** quotes the "small values" sentence as the no-op reading of
  separators. This reading confirms the quotation is the paper's, in BERT
  (an encoder) and ViT; the causal-decoder question [THEORY-117](../theory.d/THEORY-117.md) raises is not
  touched by what was read.
- **[THEORY-019](../theory.d/THEORY-019.md)** (positional sink) is consistent with it: the landing site
  here is chosen for low information (delimiters, background) rather than
  position.
- Nothing read bears on [SOTA-134](../practices.d/SOTA-134.md)'s gating evidence; the gated-attention
  sections were not read.

## Limitations

From what was read: the head analysis is one head (head 3, layers 10–11)
in one fine-tuned BERT and one head in one ViT, shown on a few sequences
and one image, with no counts across heads, models or seeds. "Small values"
is shown in figures, not quantified in the text read.

## Open questions

- How many heads, in how many models, show the attention-on-small-value
  pattern, and is it measured anywhere in the paper's appendices?
- Does the same hold in causal decoders (OPT-125M is in the paper's scope;
  its analysis was not read)?
- Do the experiments, which this reading did not reach, support the numbers
  the LIT note quotes?
