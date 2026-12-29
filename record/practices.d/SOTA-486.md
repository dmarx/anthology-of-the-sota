---
number: 486
status: Proposed
formerly:
- SOTA-tmp18ceg
promote_when: >-
  A post-training run with and without the attribution, hedging and refusal
  subsets, otherwise identical, reporting a factuality metric and the
  general benchmarks the claim says do not degrade, with the size and
  composition of the subsets stated. Stronger: the three kinds of example
  ablated separately, and a measure of over-refusal on answerable questions.
  What would not satisfy it: another model report repeating that it includes
  such data, or a whole-model factuality score with no arm lacking it.
consensus: unassessed
consensus_note: >-
  Measured once, by Gemini (LIT-510, Table 14), and asserted, word for word,
  in four later Google reports: Gemma (LIT-871), Gemma 2 (LIT-883), Gemma 3
  (LIT-868) and Gemma 4 (LIT-864), each "following Gemini". The Gemma
  reports give no number, dataset size or comparison. One lab stating one
  result five times is one claim, not five (DP-005). The
  literature on abstention and hallucination in post-training is not in the
  record, so where the field stands has not been assessed.
title: 'Include examples of in-context attribution, hedging and refusal in post-training data to reduce hallucination'
short_label: "Hedging and refusal data"
version: 2
history:
- version: 2
  date: '2026-12-10'
  note: >-
    Deferred to Proposed. Gemini's Table 14 (LIT-510, recorded in NOTE-255)
    is a with-and-without comparison, and LIT-510 is now a source rather
    than only the origin. The comparison is bundled and first-party, with
    nothing on the other abilities, so `promote_when` stands unchanged.
tags:
- adaptation-and-tuning
- data-pipeline
date: '2026-12-10'
source:
# LIT-510 is the only measurement: Table 14, factuality tuning against an
# arm without it. LIT-871 and LIT-864 state the result without measuring
# it, LIT-871 first and LIT-864 most recently. LIT-883 and LIT-868 carry
# the same sentence and are named in the body rather than counted again.
- LIT-510
- LIT-871
- LIT-864
introduced_by:
- LIT-510
implementations:
- Gemma 1, 2, 3 and 4 instruction-tuned models
summary: >-
  Gemini ([LIT-510](../literature.d/LIT-510.md), Table 14) measured it once. Against an arm without
  factuality tuning, the inaccurate rate fell from 7.9% to 3.4%,
  attribution rose from 40.2% to 59.7% and accurate hedging from 0% to
  69.3%, with SFT and RLHF bundled. Every Gemma report since ([LIT-871](../literature.d/LIT-871.md)
  through [LIT-864](../literature.d/LIT-864.md)) repeats the claim, with no number.
---

# SOTA-486: Include examples of in-context attribution, hedging and refusal in post-training data to reduce hallucination

## What to do

In supervised post-training data, include subsets whose responses:

- **attribute** an answer to the material in the context when the context
  supplies it, rather than answering from the model's own memory;
- **hedge** when the answer is uncertain;
- **refuse** when the model cannot know the answer.

The aim is fewer confident wrong answers, at no cost to the model's other
abilities.

## Why

Shown once, then stated four times. Gemma ([LIT-871](../literature.d/LIT-871.md), "Instruction Tuning"):
"Following Gemini, we find that including subsets of data that encourage
better in-context attribution, hedging, and refusals to minimize
hallucinations improves performance on factuality metrics, without
degrading model performance on other metrics." Gemma 2 ([LIT-883](../literature.d/LIT-883.md)) and Gemma 3
([LIT-868](../literature.d/LIT-868.md)) repeat the sentence in their data-filtering paragraphs, and Gemma
4 ([LIT-864](../literature.d/LIT-864.md), §3) repeats it again. None of the four names the factuality
metrics, the size of the subsets, how they were built, or the arm without
them. It is the same lab reporting, across four generations, a result it
published once, in the Gemini report below.

The Gemini the reports follow is [LIT-510](../literature.d/LIT-510.md) (§6.4.3 of its first version),
which first stated the practice: it tuned for attribution to a given
context, for not hallucinating on closed-book fact-seeking prompts, and
for hedging on unanswerable ones, through curated supervised fine-tuning
sets and RLHF. Unlike the Gemma reports it gives a comparison (Table 14):
against an instruction-tuned Gemini Pro without the factuality-focused
adaptation, the inaccurate rate on its factuality set fell from 7.9% to
3.4%, attribution (AIS) rose from 40.2% to 59.7%, and accurate hedging
from 0% to 69.3%. That is SFT and RLHF together, on Google's own
challenge sets, with no measure of the other abilities the Gemma
sentence says do not degrade. On the two sets that report intervals, the arms'
intervals do not overlap. It is the practice's evidence.

The mechanism the sentence implies is plausible, and that is all it is: a
model that has seen responses which stop short of an unsupported claim has
an alternative to inventing one. Nothing in the record isolates it.

## Conditions

**One first-party comparison, bundled.** Gemini's Table 14 is the only
measurement. It is from the lab that recommends the practice, on that
lab's own challenge sets, and it tunes the three behaviours together
through SFT and RLHF. It is why this practice is `Proposed`. Without a
second lab, an unbundled ablation or the other abilities measured, it
cannot be `Active`.

**Refusal has a cost that "without degrading other metrics" does not
measure.** A model trained to refuse more will refuse some questions it
could answer. None of the reports gives an over-refusal rate tied to this
data. Gemma 4 mentions keeping "unjustified refusals low" in its safety
section, without a number or a link to these subsets.

**Attribution presupposes context.** The attribution examples help when
the answer is in the prompt; they say nothing about closed-book questions,
where only hedging and refusal apply.

**The three are bundled.** Attribution, hedging and refusal are different
behaviours, reported as one intervention. Which of them does the work, if
any does, is unknown.

## Source

Gemini Team (2023), [LIT-510](../literature.d/LIT-510.md) — Gemini 1.0, §6.4.3, Table 14.
Gemma Team (2024), [LIT-871](../literature.d/LIT-871.md) — Gemma, "Instruction Tuning".
Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md) — Gemma 4, §3.
The same sentence: Gemma 2, [LIT-883](../literature.d/LIT-883.md), §4; Gemma 3, [LIT-868](../literature.d/LIT-868.md), §3.

## Known implementations

- Gemma 1, 2, 3 and 4 instruction-tuned models
