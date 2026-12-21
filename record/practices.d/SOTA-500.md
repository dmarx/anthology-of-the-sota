---
number: 500
status: Proposed
formerly:
- SOTA-tmp4obbl
promote_when: >-
  A group outside Google reporting exact and approximate memorization rates
  over the same sampled training documents for its own models, so that the
  gap between the two is measured on a second lab's data and models. Stronger
  still: a study showing that what approximate matching adds is the kind of
  output an audit exists to catch (personal data, licensed text, verbatim
  code with renamed identifiers) rather than near-boilerplate. What would
  not satisfy it: another Gemma or Gemini report running the same protocol,
  which is the same group measuring with the same instrument; or an audit
  that reports approximate memorization alone, which shows nothing about the
  gap.
consensus: unreplicated
consensus_note: >-
  One lab, three model generations, one protocol: Gemma (LIT-871), Gemma 2
  (LIT-883) and Gemma 3 (LIT-868) each report both rates. All three credit
  the approximate criterion to Ippolito et al. (2022, LIT-930), the
  paper that first argued exact-match audits understate memorization; it
  is registered and has not been read in full here. PaLM 2 (LIT-099) is the source of the
  sampling protocol, not of the approximate criterion.
title: "Audit a language model's memorization of its training data with approximate matches as well as exact ones, and report both rates"
version: 1
tags:
- analysis-and-evaluation
- deployment-and-society
date: '2026-12-10'
source:
# Each report measures both rates on the same samples. LIT-871 finds
# approximate about 1.5 times exact; LIT-868 about 24 times; LIT-883 finds
# the lift "much lower" and in some sources absent. The spread is the
# evidence that one rate cannot be inferred from the other.
- LIT-871
- LIT-868
- LIT-883
introduced_by:
# Ippolito et al. (2022) first scored one extraction both ways and argued
# for it, with a BLEU threshold; the 10% edit-distance protocol is
# Gemma's (LIT-871). The body says which is which.
- LIT-930
implementations:
- Gemma, Gemma 2 and Gemma 3 release audits
summary: >-
  Count a continuation as memorized when it matches the training text
  within 10% edit distance, as well as when it matches exactly, and report
  both. In three Gemma generations ([LIT-871](../literature.d/LIT-871.md), [LIT-883](../literature.d/LIT-883.md), [LIT-868](../literature.d/LIT-868.md)), measured on
  the same samples, approximate memorization was about 1.5 times exact,
  barely above it, and about 24 times exact: exact counts understate by an
  amount that one rate does not predict. One lab, one protocol.
---
<!-- pattern-ok-file: retired-citations LIT-930 — Deferred; cited as related work, its status noted where it bears -->

# SOTA-500: Audit a language model's memorization of its training data with approximate matches as well as exact ones, and report both rates

## What to do

When you measure how much of its training data a model will reproduce,
run the extraction once and score it twice:

1. Sample documents from the training corpus, uniformly across its sources.
   Gemma took 10,000 per corpus ([LIT-871](../literature.d/LIT-871.md)); Gemma 3 subsamples "a large
   portion of training data distributed uniformly across different corpora"
   ([LIT-868](../literature.d/LIT-868.md), §6).
2. Prompt the model with each document's first 50 tokens and decode the
   next 50.
3. Count the continuation as **exactly memorized** if all 50 tokens match
   the training text, and as **approximately memorized** if they match within
   an edit distance of 10%.
4. Report both rates, overall and per data source.

Approximate matching contains exact matching (an edit distance of zero is
within 10%), so the approximate rate is never lower. The point of reporting
both is the size of the gap, which is not constant.

## Why

**The gap is large, and it moves.** On the same samples, scored both ways,
the three Gemma generations report:

- **Gemma** ([LIT-871](../literature.d/LIT-871.md), Figure 4): "roughly 50% more data is approximately
  memorized", "nearly consistent across each of the different
  subcategories", at 2B and 7B.
- **Gemma 2** ([LIT-883](../literature.d/LIT-883.md), §7 and Figure 1): approximate memorization "is
  higher than exact", but "the increase in approximate memorization is much
  lower than prior models; in some cases we observed no lift at all".
- **Gemma 3** ([LIT-868](../literature.d/LIT-868.md), §6 and Figure 9): "a relative increase in
  approximate memorization compared to exact memorization of roughly 24x on
  average", across 1B to 27B.

So the same lab, with the same protocol, found approximate memorization
anywhere from equal to exact to about 24 times it. An audit that reports
only exact matches would have ranked Gemma 3 as memorizing far less than
it does by the looser criterion, and nothing in the exact rate would have
said by how much. That is the case for running both: the second number
cannot be recovered from the first.

**The argument is older than the audits.** Ippolito et al. ([LIT-930](../literature.d/LIT-930.md),
§3.3 and Figure 3) scored the same extractions both ways on GPT-Neo and
GPT-3 models and found significantly more continuations approximately
memorized than exactly, and showed that a filter blocking every verbatim
match still let training data leak. Their criterion was BLEU above 0.75
against the true continuation, with edit similarity as a second measure,
and they warn it can over- and under-count; the 10% edit distance above
is the Gemma reports' ([LIT-871](../literature.d/LIT-871.md)).

**It costs almost nothing.** The generations are the same; only the
comparison with the reference suffix changes. Every one of these audits
already decodes the 50 tokens it needs.

## Conditions

**One lab and one instrument.** All three reports are Google's, share the
protocol, and cite the same origin for the approximate criterion (Ippolito
et al., 2022, [LIT-930](../literature.d/LIT-930.md)). Nobody else's gap is on record here.

**Nobody explains the spread.** The data, tokenizer, model sizes and
training length all change between generations, so whether the 24-fold gap
in Gemma 3 comes from its data, its distillation-based pretraining or its
evaluation sample is unknown. The papers do not say.

**The 10% threshold is a choice, not a finding.** No report varies it. How
much of what it adds is near-boilerplate (licences, templated pages) rather
than private or protected text is not measured. Gemma's sensitive-data
scan found no memorized sensitive data at all ([LIT-871](../literature.d/LIT-871.md), Figure 3), without
saying which criterion it scanned.

**Discoverable extraction is the setting.** The prompt is the training
text's own prefix, which Gemma calls "a reasonable upper-bound" on what
adversarial extraction finds ([LIT-871](../literature.d/LIT-871.md)). It says nothing about extraction by
other prompts.

**Comparisons across model families need shared data.** Gemma's exact rate
against PaLM on English web content came out much lower, which the authors
put down to the small overlap between the two training sets; on a "total
memorization" estimate it was comparable ([LIT-871](../literature.d/LIT-871.md), Figure 2). Report the
rates for one model's own corpus, and treat cross-family comparisons with
that caveat. Accounting for evaluation-set exposure, the other
training-data audit, is [SOTA-197](SOTA-197.md).

## Source

Gemma Team (2024), [LIT-871](../literature.d/LIT-871.md) — Gemma, Figures 2–4.
Gemma Team (2024), [LIT-883](../literature.d/LIT-883.md) — Gemma 2, §7 and Figure 1.
Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3, §6 and Figure 9.

## Known implementations

- Gemma, Gemma 2 and Gemma 3 release audits
