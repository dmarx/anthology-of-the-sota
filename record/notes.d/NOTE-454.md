---
number: 454
status: Skimmed
formerly:
- NOTE-tmp0vlma
paper: 'LIT-154'
title: '2 OLMo 2 Furious'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for the mid-training stage only. At 7B, decaying the learning rate
  to zero over 50B tokens of a higher-quality mix beat decaying over 50B
  tokens of the pretraining mix by 1.2 points of OLMES and 1.3 of MMLU, and
  adding math sources took a 200-question GSM8K development set from 28.5 to
  52.0 (Table 11, one run per mix). The rest of the paper, including the
  stability recipe it is filed for, was not read.
---
<!-- pattern-ok-file: retired-citations SOTA-597 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-454: 2 OLMo 2 Furious

**This note is `Skimmed`, not `Read`.** It records a reading made on
2026-12-10 while filing a practice about raising the share of high-quality
data late in pretraining. Read, from the arXiv PDF as extracted text: the
end of §4.1 (the peak-learning-rate experiments, Table 8 and Figure 11's
caption), §4.2 and §4.3 (Tables 9, 10 and 11 and the text around them), and
the footnote defining the GSM* development set (§2). Not read: the
abstract and introduction beyond the contents list, §2's architecture and
data except that footnote, §3 (the stability recipe), §4.4 onwards
(the math mix, microannealing, checkpoint averaging), post-training,
and the appendices. No figure was rendered. There is no claims table, as
the template reserves one for a `Read` note.

## Contribution

From the part read: a pretraining run split into two stages, a long
pretraining stage on the general mix and a short **mid-training** stage
(5–10% of training FLOPs) in which the learning rate decays linearly to
zero over a curated higher-quality mixture, Dolmino Mix 1124. The paper
traces the idea to Abdin et al. (2024) and OpenAI (2024), neither in the
record.

## Key insight

The decay stage and the data switch are two separate effects, and the
paper's Table 11 is one of the few places they are measured apart:
decaying on the pretraining mix shows what the decay alone does, and each
other row shows what a different mix adds on top at the same token count.

## Assumptions

- Mid-training starts from pretraining checkpoints at 4T tokens (1B, 7B),
  5T (13B) and 7T (32B) (Table 9 caption)
- Mid-training lengths of 50B (7B), 100B and 300B tokens (13B, 32B), with
  the learning rate decayed linearly to zero (§4.1, §4.2)
- The released 7B, 13B and 32B mid-trained checkpoints average three runs
  on different data orders ("souping"); the 1B is a single run (Table 9
  caption)
- GSM*: 200 of GSM8K's 1,319 test questions, used as a development set
  once the authors saw poor math after pretraining; the other 1,119 are
  held out (§2 footnote). GSM8K's training split is in some mixes
  (Table 10)

## Key results

- **Mix comparison** (Table 11; 7B from the 4T checkpoint; 50B tokens per
  run; one run each). OLMES multiple choice / OLMES generative / MMLU /
  GSM*:
  - pretraining checkpoint, no decay: 69.6 / 63.2 / 59.8 / 28.5
  - decay on the pretraining mix: 74.0 / 64.5 / 61.8 / 27.0
  - decay on quality-filtered web (FineWeb-Edu ≥ 2 within DCLM's top 7%)
    plus reference sources: 75.2 / 63.8 / 63.1 / 28.5
  - the same plus instruction data: 74.2 / 64.1 / 63.0 / 46.0
  - the same plus math: 75.7 / 69.7 / 62.3 / 52.0
  - the same plus math and instruction data: 75.7 / 70.2 / 63.1 / 46.5
  - The text calls the pretraining-mix decay's MMLU gain "+20"; the table
    gives 59.8 → 61.8, so +2.0
- **Before and after mid-training** (Table 9, average over ten
  benchmarks): 1B 31.9 → 43.7, 7B 53.0 → 62.9, 13B 58.9 → 68.3, 32B 66.3 →
  73.3; GSM8K 7B 24.1 → 67.5. These set a decayed model against an
  undecayed one, so they do not isolate the data
- **Peak learning rate** (Table 8; OLMES cloze validation): after 300B
  pretraining tokens and a 50B decay, peaks 3, 6, 9 and 12 × 10⁻⁴ give 62.5,
  63.9, 64.1 and 63.6; after 2T tokens and a 100B high-quality decay, 3 and
  6 × 10⁻⁴ give 73.8 and 73.9. The text reports GSM8K 2.8 points better at
  the higher peak in that last pair, and calls it a data point, not a
  result

## Claims

Not filled: the note is `Skimmed`.

## Method

Not read beyond the mid-training procedure above.

## Concepts

- **Mid-training** — the paper's name for the final stage of pretraining,
  5–10% of training FLOPs, on a curated mix with the learning rate decayed
  to zero
- **Dolmino Mix 1124** — the curated mid-training mixture (Tables 5 and 10)
- **Microannealing** — named in §4.2 as a cheap way to assess one source
  for the mix; §4.4.2, where it is described, was not read

## Connections

The two-stage idea is cited to Abdin et al. (2024a) and OpenAI (2024),
neither in the record. MiniCPM ([LIT-144](../literature.d/LIT-144.md)) runs a comparable test inside a
warmup-stable-decay schedule.

## Recommendations

Not drawn: the note is `Skimmed`.

## Bearing on the record

- **[SOTA-597](../practices.d/SOTA-597.md)** (raise the share of high-quality data in the final
  decay): Table 11 is its primary evidence, the matched-token comparison of
  a high-quality decay against a pretraining-mix decay. That practice was
  filed on the same day from this reading; it rests on Table 11 alone, not
  on the sections of the paper this note did not read.
- **[SOTA-140](../practices.d/SOTA-140.md)** (warmup-stable-decay): Table 11's first two rows are the
  decay alone, +4.4 OLMES at 7B, consistent with most of the gain arriving
  in the decay. Not a schedule comparison.

## Limitations

- One run per mix in Table 11, and the mixes were chosen on the suite they
  are reported on
- GSM* is a development subset of GSM8K's test split, and the math mixes
  contain GSM8K's training split
- Of this note: none of the stability recipe was read

## Open questions

- Does concentrating the same high-quality tokens in the decay beat
  spreading them through pretraining at equal exposure? Table 11 does not
  test it
- What does §4.4.2's microannealing show about assessing one source at a
  time, and does it agree with the full-mix runs?
- Are the stability claims (§3) supported by ablations? Not read here
