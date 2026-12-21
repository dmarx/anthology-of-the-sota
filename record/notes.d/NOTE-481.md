---
number: 481
status: Skimmed
formerly:
- NOTE-tmpha1oh
paper: LIT-137
title: 'Gated Delta Networks: Improving Mamba2 with Delta Rule'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for two tables. At 1.3B on 100B FineWeb-Edu tokens, the gated
  delta rule beat ungated DeltaNet on WikiText perplexity (16.42 against
  17.71), the commonsense average (55.32 against 52.14) and retrieval
  (30.6 against 26.2). On the pass-key needle test the ungated rule kept a
  lone key better at 2K–8K tokens, which the paper itself calls decay
  hurting retention.
---
<!-- pattern-ok-file: retired-citations SOTA-490, SOTA-526 — Proposed/Superseded; cited as related work, its status noted where it bears -->

# NOTE-481: Gated Delta Networks: Improving Mamba2 with Delta Rule

Skimmed, not read. While filing a practice superseded by this paper's
result (2026-12-10), the arXiv PDF was read as extracted text for the
table of update rules in §3, §3.2 (the single-needle case study) with
Table 2, the setup paragraph of §4, Table 3 and the retrieval table beside
it. Not read: the chunkwise algorithm (§3.3), the length-extrapolation and
LongBench results, the throughput figure, the ablations of §B.2 and the
rest of the appendix. No figure was rendered.

## Contribution

Not assessed in full. From what was read: a recurrence that puts Mamba2's
data-dependent decay on the delta rule, S ← α S (I − β k kᵀ) + β v kᵀ, and
a controlled comparison against both parents at 1.3B.

## Key insight

The two parents fail differently. A global decay forgets too fast to keep
a lone item; a delta rule without decay cannot clear a crowded state. The
gated rule trades a little of the first for much of the second (§3.2).

## Assumptions

- 1.3B parameters, 100B FineWeb-Edu tokens, AdamW at peak 4e-4, weight
  decay 0.1, clipping 1.0, cosine schedule with 1B tokens of warmup, batch
  0.5M tokens, 4K training length, Llama2 tokenizer, all models under
  identical conditions (§4)
- α uses Mamba2's parameterisation (§3 footnote)
- Seeds not stated where read

## Key results

- **Language modelling and commonsense** (Table 3, 1.3B), DeltaNet /
  Gated DeltaNet / Mamba2: WikiText perplexity 17.71 / 16.42 / 16.56;
  LAMBADA perplexity 16.88 / 12.17 / 12.56; average over eight tasks
  52.14 / 55.32 / 54.89. Transformer++ 18.53 and 52.25. Hybrids H1 and H2
  average 56.40 and 56.18
- **Retrieval** (table beside Table 3; SWDE, SQuAD, FDA, TriviaQA, NQ,
  Drop): average DeltaNet 26.2, Mamba2 29.8, Gated DeltaNet 30.6,
  Transformer++ 37.0, H1 39.0
- **Single needle** (Table 2, 1.3B), DeltaNet / Mamba2 / Gated DeltaNet:
  S-NIAH-1 (pass-key, repeated synthetic context) at 1K, 2K, 4K, 8K: 97.4,
  96.8, 99.0, 98.8 / 99.2, 98.8, 65.4, 30.4 / 98.4, 88.4, 91.4, 91.8.
  S-NIAH-2 (number in an essay haystack) at 1K–8K: 98.4, 45.6, 18.6, 14.4 /
  99.4, 98.8, 56.2, 17.0 / 100.0, 99.8, 92.2, 29.6. S-NIAH-3 (uuid) at
  1K–4K: 85.2, 47.0, 22.4 / 64.4, 47.6, 4.6 / 86.6, 84.2, 27.6

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The gated delta rule beats Mamba2 and DeltaNet on language modelling and commonsense at 1.3B | moderate | Table 3, one comparison under one recipe, single runs as far as read |
| C2 | Decay hurts memory retention | moderate | Table 2 S-NIAH-1: DeltaNet near perfect at every length, Mamba2 falls past 2K, Gated DeltaNet in between |
| C3 | Gating lets the state filter and clear irrelevant content | moderate | Table 2 S-NIAH-2/3: DeltaNet collapses with length, the gated models hold up better |
| C4 | Gated DeltaNet "consistently outperforms" the other linear models | weak as worded | True of the averages read; not of S-NIAH-1, where DeltaNet leads from 2K |

## Method

Only the update-rule table of §3 was read: DeltaNet S_t = S_{t−1}(I − β_t
k_t k_tᵀ) + β_t v_t k_tᵀ, and Gated DeltaNet the same with α_t multiplying
S_{t−1}. The chunkwise algorithm and block design were not read, beyond a
figure label showing L2 normalisation on keys and queries.

## Concepts

- **S-NIAH-1/2/3**: RULER's single-needle tests, the first with repeated
  synthetic filler, the other two with essays as the haystack (§3.2)

## Connections

The delta update is [LIT-900](../literature.d/LIT-900.md)'s, parallelised in [LIT-195](../literature.d/LIT-195.md); the decay is
Mamba2's ([LIT-162](../literature.d/LIT-162.md)). Not otherwise read.

## Recommendations

- **R1** — Give a delta-rule layer a data-dependent decay gate.
  *Strength:* moderate at 1.3B (C1). Already filed as [SOTA-135](../practices.d/SOTA-135.md)

## Bearing on the record

**[SOTA-135](../practices.d/SOTA-135.md)** (gated delta rule): its source. Table 3 is the comparison
behind it. Table 2's S-NIAH-1 column qualifies its summary's "consistently
beat both parents": the ungated DeltaNet kept a lone pass-key better at
2K–8K. A sentence saying so was appended to [SOTA-135](../practices.d/SOTA-135.md) on 2026-12-10.

**[SOTA-526](../practices.d/SOTA-526.md)** (plain delta rule, no decay gate; `Superseded`):
evidence against it. Table 3 is what supersedes it, and the S-NIAH-1
column is the retention cost it described, which this note records as the
part not retired.

**[SOTA-490](../practices.d/SOTA-490.md)** (L2-normalised keys, no output denominator): adoption
only. The recurrence read has no output denominator and the block diagram
labels the keys and queries L2-normalised; nothing read ablates either.

## Limitations

- Single runs as far as read; no seeds or error bars seen
- One scale (1.3B) for the comparisons read; a 400M ablation table exists
  in the appendix and was not read
- Of this note: two tables, one case study and the setup paragraph only

## Open questions

- Do the appendix ablations at 400M separate the gate's contribution from
  other block-design differences (short convolution, output gate)?
- Does the S-NIAH-1 retention gap persist past 8K?
- How do the length-extrapolation and LongBench results, not read here,
  bear on the retention trade?
