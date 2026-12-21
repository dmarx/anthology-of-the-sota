---
number: 597
status: Proposed
formerly:
- SOTA-tmpvkt8r
promote_when: >-
  A comparison at matched total exposure: the same high-quality tokens
  either concentrated in the final decay or spread evenly through
  pretraining, same model, same token budget, same schedule, with more than
  one run per arm and benchmarks not used to choose the mix. That is the
  claim the instruction's wording implies and no paper in the record has
  tested. Also strengthening: a second group's matched-token comparison of a
  high-quality decay mix against the pretraining mix, above 7B. What would
  not satisfy it: a model report saying it upweights quality data late; a
  before-and-after comparison of a decayed checkpoint against an undecayed
  one, which measures the learning-rate decay as much as the data.
consensus: emerging
consensus_note: >-
  Two independent groups compare a decay on higher-quality data with a
  decay on the pretraining mix and both find the former better: MiniCPM
  (LIT-144, 1.2B and 2.4B) and OLMo 2 (LIT-154, 7B), single runs each.
  Gemma (LIT-871) adopts it, citing Gemini (LIT-510), with no comparison. Neither controlled comparison holds the high-quality
  data's total exposure fixed against spreading it through pretraining.
title: 'Raise the share of high-quality data in the final learning-rate decay of pretraining, rather than holding it back for fine-tuning'
version: 1
tags:
- data-pipeline
- training-optimization
date: '2026-12-10'
source:
# LIT-154 (OLMo 2, Table 11) holds the cleanest comparison: 7B, from one 4T
# checkpoint, 50B decay tokens under one schedule, pretraining mix against
# higher-quality mixes. LIT-144 (MiniCPM, Table 1) compares a decay with
# high-quality and SFT data mixed in against a decay on pretraining data
# alone, both followed by the same SFT.
- LIT-154
- LIT-144
introduced_by:
# Gemma (February 2024) is the first work in the record to state it, citing
# Gemini (LIT-510), whose older form stages toward domain-relevant data,
# not high-quality data; the body says so. MiniCPM (April 2024) is the
# first to test it.
- LIT-871
implementations:
- Gemma (staged mixture, weights not given)
- MiniCPM (high-quality and SFT data in the WSD decay)
- OLMo 2 (Dolmino Mix 1124 in a separate mid-training decay)
summary: >-
  In the last stretch of pretraining, as the learning rate decays, change
  the mixture toward higher-quality sources (and, where you have it,
  SFT-style data). At 7B and 50B decay tokens, OLMo 2 ([LIT-154](../literature.d/LIT-154.md)) gained 1.2
  points of OLMES and 1.3 of MMLU over decaying on the pretraining mix;
  MiniCPM ([LIT-144](../literature.d/LIT-144.md)) found decaying on such data beat decaying without it and
  then fine-tuning on it. Single runs; nobody has tested concentrating the
  data late against spreading the same data evenly.
---
<!-- pattern-ok-file: retired-citations SOTA-251 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-597: Raise the share of high-quality data in the final learning-rate decay of pretraining, rather than holding it back for fine-tuning

## What to do

Change the data mixture for the final stage of pretraining, the stretch in
which the learning rate decays, so that it is weighted toward your
highest-quality sources:

1. Keep the large, coarser corpus for the bulk of training.
2. For the decay (OLMo 2 ran 50B to 300B tokens after 4T to 7T; MiniCPM's
   decay is about 10% of training), switch to a mixture that up-weights
   quality-filtered web text, reference material (papers, encyclopedia,
   Q&A) and, for capabilities you need, domain data such as math. MiniCPM
   also mixes SFT-style data in at this point.
3. Keep fine-tuning afterwards. The evidence is for starting the
   specialisation in the decay, not for replacing the SFT stage.

Gemma ([LIT-871](../literature.d/LIT-871.md)) describes its version as staging the corpus mixture "to
increase the weight of relevant, high-quality data towards the end of
training", following Gemini, and gives neither the weights nor the stages.
That Gemini is [LIT-510](../literature.d/LIT-510.md) (§4 of its first version), which staged its
training "to alter the mixture composition during training – increasing
the weight of domain-relevant data towards the end of training", with the
mixtures set by ablations on smaller models that it does not report. It
is the older, narrower form: domain-relevant rather than higher-quality
data, and not tied to the learning-rate decay.

## Why

**At matched decay tokens, the high-quality mixture wins.** OLMo 2
([LIT-154](../literature.d/LIT-154.md), Table 11) took one 7B checkpoint pretrained on 4T tokens and
decayed the learning rate linearly to zero over 50B tokens of each of
several mixtures. Decaying on the pretraining mix itself took the
checkpoint from 69.6 to 74.0 on OLMES (multiple choice) and from 59.8 to
61.8 on MMLU, which is the decay alone. Decaying instead on a mix of
quality-filtered web and reference data reached 75.2 and 63.1: 1.2 and 1.3
points more, from the data. Adding math sources to that mix took the
200-question GSM8K development set from 28.5 to 52.0 and OLMES generative
tasks from 63.8 to 69.7. One run per mix. The full pipeline (Table 9) raised the 7B's average
over ten benchmarks from 53.0 to 62.9, but that compares a decayed model
with an undecayed one and is not the effect of the data.

**Starting in the decay beats waiting for fine-tuning.** MiniCPM ([LIT-144](../literature.d/LIT-144.md),
§5, Table 1) branched its 2.4B from a stable-stage checkpoint and decayed it
on pretraining data only (A-1) or with high-quality and SFT data mixed in
(A-2), then gave both the same 4B-token SFT. A-2 led on every benchmark:
C-Eval 52.6 against 40.0, MMLU 50.9 against 44.6, GSM8K 42.3 against 27.7,
HumanEval 30.4 against 27.7. At 1.2B, decaying with the data (B-3) beat
decaying without it and fine-tuning for 6B tokens (B-1) on MMLU (49.6
against 47.9), MATH (10.5 against 7.9) and C-Eval (49.1 against 40.9), and
lost on GSM8K (31.8 against 34.2). Doubling the SFT to 12B tokens (B-2)
changed almost nothing, which is the authors' evidence that the gap is not
SFT length. The authors conclude that "specialization and enhancement of
model capabilities should start from the decay phase". One run per arm.

**Why the decay.** MiniCPM's argument is that most of the loss reduction in
a warmup-stable-decay run happens in the decay ([SOTA-140](SOTA-140.md)), so data placed
there is what the final model fits most closely, and a small high-quality
set seen only in a short final stage is not repeated across an open-ended
stable stage. That is an argument; neither paper isolates it.

## Conditions

**Not tested against spreading the same data evenly.** Both comparisons
set a high-quality decay against a decay that never sees that data. Whether
concentrating the data at the end beats mixing the same tokens through the
whole run, at equal total exposure, is untested in the record, and that is
what "raise the weight towards the end" claims over its alternative.

**Benchmarks chose the mixes.** OLMo 2 picked its mid-training sources on
the same development suite it reports, and its GSM8K development set is
200 questions sampled from the test split, with GSM8K's training split in
the math mix. MiniCPM's SFT data is "knowledge and ability-oriented", and
its gains are largest on the benchmarks that data resembles.

**Scale.** 1.2B to 7B for the controlled comparisons. OLMo 2 applied the
recipe at 13B and 32B without a matched control.

**It assumes a decay phase.** Under warmup-stable-decay ([SOTA-140](SOTA-140.md)) the
decay is where to switch; OLMo 2 decays from a checkpoint of a run that was
not designed around it. A schedule that never decays sharply has no
obvious place for the switch. [SOTA-251](SOTA-251.md) makes the same move for image
resolution: train cheap during the stable stage, raise it in the decay.

**Single runs throughout**, and the general-benchmark gain at matched
tokens is about a point.

## Source

OLMo Team (2024), [LIT-154](../literature.d/LIT-154.md) — OLMo 2, §4 and Tables 9 and 11, the matched
decay comparison.
Hu et al. (2024), [LIT-144](../literature.d/LIT-144.md) — MiniCPM, §5 and Table 1, decay against SFT.
Gemma Team (2024), [LIT-871](../literature.d/LIT-871.md) — the first statement in the record, without
evidence.

## Known implementations

- Gemma (staged mixture, weights not given)
- MiniCPM (high-quality and SFT data in the WSD decay)
- OLMo 2 (Dolmino Mix 1124 in a separate mid-training decay)
