---
number: 460
status: Skimmed
formerly:
- NOTE-tmp2ajxh
paper: 'LIT-144'
title: 'MiniCPM: Unveiling the Potential of Small Language Models with Scalable Training Strategies'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for the two-stage pretraining experiment only. Decaying a 2.4B
  stable-stage checkpoint on high-quality and SFT data mixed into the
  pretraining data, then running the same SFT, beat decaying on pretraining
  data alone on all seven benchmarks reported, MMLU 50.9 against 44.6 and
  GSM8K 42.3 against 27.7 (§5, Table 1, one run per arm). The WSD schedule
  and the wind-tunnel experiments were not read.
---
<!-- pattern-ok-file: retired-citations SOTA-597 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-460: MiniCPM: Unveiling the Potential of Small Language Models with Scalable Training Strategies

**This note is `Skimmed`, not `Read`.** It records a reading made on
2026-12-10 while filing a practice about raising the share of high-quality
data late in pretraining. Read, from the arXiv PDF as extracted text: §5
("Two Stage Pre-training Strategy") in full with its Table 1, and, while
writing this note, §6.2's paragraphs on the stable, decay and SFT stages of
the released model. Not read: the abstract beyond its first lines, §2–§4
(the model wind tunnel and the WSD schedule itself, including the "10%
steps are enough" result this record's [SOTA-140](../practices.d/SOTA-140.md) relies on), §6.3 onwards,
the evaluation sections and the appendices. No figure was rendered. There
is no claims table, as the template reserves one for a `Read` note.

## Contribution

From the part read: a test of putting high-quality and SFT-style data into
the decay stage of a warmup-stable-decay run, rather than only into a
separate SFT stage afterwards.

## Key insight

The authors' argument (§5) is that most of the loss reduction in a WSD
run arrives in the decay, so data introduced there is fitted most closely,
and that a small high-quality set kept for a short final stage is not
repeated across an open-ended stable stage.

## Assumptions

- Branches from stable-stage checkpoints of MiniCPM-2.4B (an intermediate
  one) and MiniCPM-1.2B (the last one) (§5)
- The decay mixture is "high-quality unlabeled data and SFT data mixed
  into pre-training data"; its proportions in the ablation are not given in
  §5
- The decay length in the ablation is not stated in §5. For the released
  model (§6.2): exponential decay over 5,000 steps (20B tokens) after about
  1T stable-stage tokens, then a separate SFT of about 6B tokens on SFT data
  like the decay's, without pretraining data

## Key results

Table 1, one run per arm. C-Eval / CMMLU / MMLU / GSM8K / MATH / HumanEval
/ MBPP:

- **A-1** (2.4B, decay on pretraining data only, then 4B-token SFT): 40.0 /
  41.5 / 44.6 / 27.7 / 5.1 / 27.7 / 24.4
- **A-2** (2.4B, decay with high-quality and SFT data, then the same SFT):
  52.6 / 51.1 / 50.9 / 42.3 / 5.4 / 30.4 / 30.3
- **B-1** (1.2B, decay on pretraining data, 6B-token SFT): 40.9 / 41.5 /
  47.9 / 34.2 / 7.9 / 43.9 / 30.5
- **B-2** (1.2B, decay on pretraining data, 12B-token SFT): 41.2 / 42.0 /
  47.9 / 34.4 / 7.3 / 43.9 / 29.8
- **B-3** (1.2B, decay with high-quality and SFT data, 6B-token SFT): 49.1 /
  46.8 / 49.6 / 31.8 / 10.5 / 44.5 / 32.8

A-2 leads A-1 on all seven. B-3 leads B-1 on six and trails on GSM8K. B-2
against B-1 changes almost nothing, which the authors take as showing the
gap is not SFT length. Their conclusion: "specialization and enhancement of
model capabilities should start from the decay phase".

## Claims

Not filled: the note is `Skimmed`.

## Method

Not read beyond the experiment above.

## Concepts

- **Two-stage pre-training** — the paper's name for a stable stage on
  large coarse data followed by a decay stage on a mixture enriched with
  high-quality and SFT data

## Connections

Not read.

## Recommendations

Not drawn: the note is `Skimmed`.

## Bearing on the record

- **[SOTA-597](../practices.d/SOTA-597.md)** (raise the share of high-quality data in the final
  decay): Table 1 is one of its two sources, the decay-against-SFT
  comparison. It does not test concentrating the data late against
  spreading it through pretraining.
- **[SOTA-140](../practices.d/SOTA-140.md)** (warmup-stable-decay): this paper is its source; the part
  read here is the data use the practice mentions as a benefit, not the
  schedule evidence, which was not read.

## Limitations

- One run per arm; no seeds or spreads
- The decay mixture's composition and length in the ablation are not given
  in §5, and the SFT-style data resembles several benchmarks it is scored
  on
- Of this note: the WSD sections were not read

## Open questions

- How large was the decay in the ablation, and what share of it was SFT
  data?
- Would the same data spread through the stable stage, at equal exposure,
  do as well?
