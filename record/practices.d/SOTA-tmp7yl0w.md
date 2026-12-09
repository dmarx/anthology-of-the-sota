---
status: Proposed
promote_when: >-
  A measurement of how much of the untrained bits-per-byte head start
  survives training: the same network trained under several tokenizers at
  matched compute, more than one seed per arm, with bits per byte reported
  beside each tokenizer's untrained baseline and beside a downstream score.
  Either a result that the head start vanishes after training or one that
  it persists would settle it; a further derivation for untrained models
  would not.
title: 'Do not read a bits-per-byte difference across tokenizers as a difference in model quality'
version: 1
tags:
- analysis-and-evaluation
- representation-and-encoding
date: '2026-12-09'
source:
- LIT-tmps8wjj
introduced_by:
- LIT-tmps8wjj
implementations: []
consensus: unreplicated
consensus_note: >-
  One paper. That bits per byte depends on the tokenizer for an untrained
  model is an identity plus exact token counts and is not in doubt. How
  large the dependence is after training is unmeasured, and the paper's
  trained-model correlations run on models that match neither parameters
  nor compute. The record's cross-tokenizer comparisons (LIT-679,
  LIT-tmpr73ij, LIT-tmpqo6u9, and LIT-tmpkekwi's bits per character across
  vocabulary sizes) report the metric without the baseline.
summary: >-
  Schaeffer et al. (2026), [LIT-tmps8wjj](../literature.d/LIT-tmps8wjj.md). A model that has learned nothing
  scores BPB = (tokens per byte) × log V, which differs by tokenizer: on
  English BPE it is lowest at V = 24,114 (3.24) and 3.93 at about a million.
  So bits per byte is not tokenizer-agnostic, and minimising it is not a way
  to pick a vocabulary size. Report each tokenizer's untrained baseline
  beside it, and decide on downstream scores.
---

<!-- inactive-ok-file: SOTA-418, SOTA-tmp2dktx, SOTA-tmpduqvi — Proposed; cited as related work, its status noted where it bears -->
# SOTA-tmp7yl0w: Do not read a bits-per-byte difference across tokenizers as a difference in model quality

## Source

- Schaeffer et al. (2026), [LIT-tmps8wjj](../literature.d/LIT-tmps8wjj.md) — Tokenizer Myths and Where To
  Find Them, §§2–4, Table 2 and Appendix E. Read as [NOTE-tmpjizjv](../notes.d/NOTE-tmpjizjv.md).

## The practice

**Bits per byte is the usual way to compare models with different
tokenizers, and it does not remove the tokenizer.** Dividing a model's
loss by the bytes it covered removes the token count from the units, not
from the score. When you compare two tokenizers, or two vocabulary sizes,
on bits per byte:

1. **Report each tokenizer's untrained baseline beside the number.** For a
   uniform model it is (tokens per byte) × log₂ V, which can be computed
   from the tokenizer and the evaluation text alone.
2. **Decide on downstream scores**, measured on the same strings the loss
   was measured on.
3. **Do not choose a vocabulary size by minimising bits per byte**, or by
   minimising Tao et al.'s unigram-normalised loss, which reintroduces the
   per-token denominator.

Comparisons inside one tokenizer are unaffected, because the head start
cancels.

## The evidence

**The identity.** [LIT-tmps8wjj](../literature.d/LIT-tmps8wjj.md) shows that a model placing uniform
probability on its V tokens scores (tokens per byte) × log V. The two
factors move in opposite directions with V and do not cancel. With exact
token counts at every vocabulary size on FineWeb-Edu, English BPE has its
minimum at V = 24,114 (3.2386 bits per byte) against 3.9320 at about a
million. The minimum is at 8,271 for code, 26,977 for French, 504 for
Hindi and 117,360 for Russian; Chinese shows none up to a million. Under
SuperBPE the gap to BPE reaches 1.74 bits per byte at a million tokens,
again for models that have learned nothing. Byte blocks of any length
score exactly 8.

**Trained models.** On TokEval's 1B-class runs, 85 tokenizers in one
24-layer network, bits per byte on each benchmark's own text correlates
weakly with its score: Pearson r from −0.30 to +0.02 across BLiMP, GSM8K,
MBPP and HumanEval. Those runs match neither parameters (0.98–1.60B with
embeddings) nor tokens, and the score spread is only 1.2–2.4 times run
noise. Held-out bits per byte does better, at Spearman −0.65 on GSM8K,
which the paper reports in an appendix. This half of the evidence is weak
in both directions.

**The metric alternative.** The same paper finds the unigram-normalised
loss that Tao et al. ([LIT-tmpps3wh](../literature.d/LIT-tmpps3wh.md)) minimise agrees with bits per
character only across model sizes, not within one ([SOTA-tmp2dktx](SOTA-tmp2dktx.md)).

## Conditions

- **Cross-tokenizer only.** [SOTA-tmpduqvi](SOTA-tmpduqvi.md)'s latent grid shares one byte
  vocabulary and is less exposed. H-Net's comparison with BPE ([LIT-679](../literature.d/LIT-679.md),
  [SOTA-418](SOTA-418.md)) and [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md)'s subword grid are not, and nor is BLT's ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md)), which
  calls bits per byte tokenizer-independent. There the untrained head
  start runs against the byte model: 8 bits per byte against about 3.9 for
  a 128k BPE at 4.4 bytes per token.
- **The size after training is unknown.** The head start is exact at
  initialisation; nobody has measured what remains after training. Until
  someone does, a cross-tokenizer bits-per-byte margin is a claim about
  the model plus an unknown tokenizer offset.

## Known implementations

None in the record report the untrained baseline.
