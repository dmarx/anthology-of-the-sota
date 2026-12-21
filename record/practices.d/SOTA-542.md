---
number: 542
status: Proposed
formerly:
- SOTA-tmpeurgp
promote_when: >-
  A second suite of models trained with different tokenizers, with seeds,
  in which the decision term (log loss over the options, renormalized)
  co-ranks with multiple-choice accuracy better than the code length of
  the correct answer does, on benchmarks beyond HellaSwag and ARC-Easy,
  and with the terms computed from exact string probabilities rather than
  harness scores. What would not satisfy it: a further algebraic argument
  that the decision term is what accuracy reads, which is already true by
  construction and says nothing about how well it tracks accuracy in
  practice.
consensus: unreplicated
consensus_note: >-
  One group's reanalysis of other groups' released runs: TokEval's 24
  tokenizers for the correlations with accuracy, TokSuite's 14 and
  TokEval's 24 for the slopes. The correlations are measured on one suite,
  on three benchmarks, of which two favour the decision term and one
  (MMLU) shows the two alike. Within one tokenizer, rescoring under a
  continuous metric is established practice (SOTA-200); across tokenizers
  nobody else has compared proxies.
title: 'To track multiple-choice accuracy smoothly across tokenizers, score the log loss renormalized over the options, not the code length of the correct answer'
version: 1
tags:
- analysis-and-evaluation
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-881 Eq. 6 (the three-term split), Table 4 and Figure 6 (which term
# moves with bits per byte across tokenizers) and Appendix G (which term
# co-ranks with accuracy). The only evidence.
- LIT-881
introduced_by:
- LIT-881
extends:
- SOTA-468
implementations: []
summary: >-
  Schaeffer and Koyejo (2026), [LIT-881](../literature.d/LIT-881.md), Eq. 6 and Appendix G. The code
  length of a correct multiple-choice answer splits into a format term
  (probability outside the options), which accuracy ignores and which
  carries most of the difference between tokenizers, and a decision term
  (log loss over the options), which accuracy reads. Across TokEval's 24
  tokenizers accuracy co-ranks with the decision term at ρ = −0.94 on
  HellaSwag and −0.89 on ARC-Easy, against −0.81 and −0.37 for the full
  code length. One suite, harness scores, one group.
---
<!-- pattern-ok-file: retired-citations SOTA-468 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-542: To track multiple-choice accuracy smoothly across tokenizers, score the log loss renormalized over the options, not the code length of the correct answer

## What to do

When models with different tokenizers are compared on a multiple-choice
benchmark and you want a continuous score rather than accuracy (to see
small differences, or trends before accuracy moves), compute for each item

    D = −log p(correct option | x) + log Σ_c p(option c | x)

the log loss of the model's distribution renormalized over the offered
options, and average it per byte of correct answers if you need a rate.
Do not use the code length of the correct answer, −log p(correct | x),
or its bits per byte: most of what moves it between tokenizers is the
probability the model puts outside the options, which accuracy does not
read.

This extends [SOTA-468](SOTA-468.md), which says not to read a bits-per-byte difference
across tokenizers as quality and to decide on downstream scores; this
practice names the smooth score that stays on the downstream side.

## Why

**The code length splits, and accuracy reads one part.** [LIT-881](../literature.d/LIT-881.md)'s Eq. 6
writes the code length of the correct string as a format term, −log
p(response is one of the options), plus a decision term, −log p(this
option | one of the options), plus a rendering term that is zero when
each option is one string. Accuracy depends only on the distribution
over the options, so it ignores the format term. The decision term is
the log loss of that distribution, a strictly proper score on what
accuracy reads; accuracy itself is not strictly proper.

**Across tokenizers, the format term carries most of the difference.**
On 49 released models, TokSuite's 16 runs of 14 tokenizers and TokEval's
33 runs of 24, each scored on MMLU, ARC-Easy, HellaSwag and GPQA by
letter and by answer text, [LIT-881](../literature.d/LIT-881.md) regresses the decision term on bits
per byte across tokenizers (Table 4, Figure 6). The slope is below one
half in all sixteen conditions, so the format term moves more. On answer
text it is 0.03–0.46; only HellaSwag text (0.46, interval 0.38–0.57 in
TokEval; 0.29, interval up to 0.59 in TokSuite) reaches above one half.
On MMLU letters the decision term is 75–83% of the bits per byte and
carries a slope of 0.05 or less, because every model is at chance there.

**The decision term tracks accuracy better.** In TokEval, which trains
one network on the same documents in the same order under each
tokenizer, accuracy co-ranks across the 24 tokenizers with the decision
term at Spearman ρ = −0.94 [−0.98, −0.83] on HellaSwag and −0.89 [−0.97,
−0.70] on ARC-Easy, and with the full code length at −0.81 [−0.89, −0.61]
and −0.37 [−0.65, −0.00] ([LIT-881](../literature.d/LIT-881.md), Appendix G). On MMLU the two are
alike, −0.43 and −0.47.

## Conditions

- **One suite for the claim itself.** The correlations with accuracy are
  TokEval's 24 tokenizers only, and on three benchmarks; GPQA's is not
  reported. The TokSuite runs contribute to the slopes, not to the
  comparison of proxies. TokEval's runs differ in parameter count
  (0.98–1.60B with embeddings) and tokens seen with the tokenizer.
- **Harness scores, not exact probabilities.** The split is algebraic
  over lm-evaluation-harness scores, which append no end symbol and score
  one tokenization of each string; the terms are not exact string
  probabilities. Two TokSuite tokenizers score differently under the
  harness's own rule, and the slopes change while the conclusion does not.
- **Multiple choice only.** On generative benchmarks many strings reach
  one outcome, and Proposition 1 shows no strictly proper score on exact
  strings is blind to the rendering term there. No such proxy is
  proposed for them.
- **Within one tokenizer it changes nothing.** The format term is then
  common to both arms; [SOTA-200](SOTA-200.md)'s rescoring under a continuous metric is
  unaffected.
- **Near chance it carries nothing.** On MMLU letters, where these 1B
  models sit at chance, the decision term barely moves; a smooth score
  cannot rescue a benchmark the models cannot do.

## Source

Schaeffer and Koyejo (2026), [LIT-881](../literature.d/LIT-881.md) — Tokenizer Myths and Where To Find
Them, Eq. 6, Table 4, Figure 6 and Appendix G. Read as [NOTE-440](../notes.d/NOTE-440.md).

## Known implementations

None in the record report the decision term.
