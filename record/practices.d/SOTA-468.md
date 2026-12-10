---
number: 468
status: Proposed
formerly:
- SOTA-tmp7yl0w
promote_when: >-
  A measurement of how much of the untrained bits-per-byte head start
  survives training: the same network trained under several tokenizers at
  matched compute, more than one seed per arm, with bits per byte reported
  beside each tokenizer's untrained baseline and beside a downstream score.
  Either a result that the head start vanishes after training or one that
  it persists would settle it; a further derivation for untrained models
  would not.
title: 'Do not read a bits-per-byte difference across tokenizers as a difference in model quality'
version: 2
history:
- version: 2
  date: '2026-12-10'
  note: >-
    Adds a protocol condition from LIT-879's Appendix E: evaluate every
    tokenizer on the same bytes of context, not the same number of
    tokens. It is an argument there, not a measurement, and the paragraph
    says so. The practice's claim and status are unchanged.
tags:
- analysis-and-evaluation
- representation-and-encoding
date: '2026-12-09'
source:
- LIT-881
introduced_by:
- LIT-881
implementations: []
consensus: unreplicated
consensus_note: >-
  One paper. That bits per byte depends on the tokenizer for an untrained
  model is an identity plus exact token counts and is not in doubt. How
  large the dependence is after training is unmeasured, and the paper's
  trained-model correlations run on models that match neither parameters
  nor compute. The record's cross-tokenizer comparisons (LIT-679,
  LIT-879, LIT-tmpqo6u9, and LIT-tmpkekwi's bits per character across
  vocabulary sizes) report the metric without the baseline.
summary: >-
  Schaeffer et al. (2026), [LIT-881](../literature.d/LIT-881.md). A model that has learned nothing
  scores BPB = (tokens per byte) × log V, which differs by tokenizer: on
  English BPE it is lowest at V = 24,114 (3.24) and 3.93 at about a million.
  So bits per byte is not tokenizer-agnostic, and minimising it is not a way
  to pick a vocabulary size. Report each tokenizer's untrained baseline
  beside it, and decide on downstream scores.
extended_by:
- SOTA-tmpeurgp
---

<!-- inactive-ok-file: SOTA-418, SOTA-464, SOTA-470, SOTA-tmpbz20n, SOTA-tmpeurgp — Proposed; cited as related work, its status noted where it bears -->
# SOTA-468: Do not read a bits-per-byte difference across tokenizers as a difference in model quality

## Source

- Schaeffer et al. (2026), [LIT-881](../literature.d/LIT-881.md) — Tokenizer Myths and Where To
  Find Them, §§2–4, Table 2 and Appendix E. Read as [NOTE-440](../notes.d/NOTE-440.md).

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

Raw per-token loss is worse still, and it errs in the other direction.
Across Tao et al.'s vocabulary sizes, with non-vocabulary parameters held
fixed, per-token loss rose as downstream accuracy rose, because a larger
vocabulary makes each token harder to predict while the model gets better
([LIT-875](../literature.d/LIT-875.md), Appendix A.10, Figure 13). Never compare vocabularies on it.

Match the evaluation context in bytes, not in tokens. With a fixed
context of N tokens, a tokenizer that packs more bytes into each token
scores each example over more bytes, and later bytes in a context are
easier to predict than early ones, so the higher-compression tokenizer
gets a lower bits per byte for a reason that is not the model. [LIT-879](../literature.d/LIT-879.md)
evaluates every compression rate at the same 8,192 bytes, and argues
(Appendix E) that Tao et al.'s token-matched evaluation "could explain"
their preference for larger vocabularies; nobody has rescored one set
of models both ways to measure the size of the effect.

Comparisons inside one tokenizer are unaffected, because the head start
cancels.

## The evidence

**The identity.** [LIT-881](../literature.d/LIT-881.md) shows that a model placing uniform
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
loss that Tao et al. ([LIT-875](../literature.d/LIT-875.md)) minimise agrees with bits per
character only across model sizes, not within one ([SOTA-464](SOTA-464.md)).

## Conditions

- **Cross-tokenizer only.** [SOTA-470](SOTA-470.md)'s latent grid shares one byte
  vocabulary and is less exposed. H-Net's comparison with BPE ([LIT-679](../literature.d/LIT-679.md),
  [SOTA-418](SOTA-418.md)) and [LIT-879](../literature.d/LIT-879.md)'s subword grid are not, and nor is BLT's ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md)), which
  calls bits per byte tokenizer-independent. There the untrained head
  start runs against the byte model: 8 bits per byte against about 3.9 for
  a 128k BPE at 4.4 bytes per token.
- **The size after training is unknown.** The head start is exact at
  initialisation; nobody has measured what remains after training. Until
  someone does, a cross-tokenizer bits-per-byte margin is a claim about
  the model plus an unknown tokenizer offset.

For multiple-choice benchmarks, [SOTA-tmpeurgp](SOTA-tmpeurgp.md) extends this practice with a smooth score that stays on the downstream side of the comparison, the log loss renormalized over the options; [SOTA-tmpbz20n](SOTA-tmpbz20n.md) rules out token count and Rényi efficiency for the same job this practice rules out bits per byte for.

## Known implementations

None in the record report the untrained baseline.
