---
number: 459
status: Skimmed
formerly:
- NOTE-tmp24v56
paper: LIT-195
title: 'Parallelizing Linear Transformers with the Delta Rule over Sequence Length'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for one ablation. In a 340M DeltaNet on 15B SlimPajama tokens,
  L2-normalised keys and queries beat the original sum (L1) normalisation
  by 3.1 WikiText perplexity (28.03 against 31.12) and on every recall
  task, with the same 1+ELU map. The paper argues it from the transition
  matrix's eigenvalues. The parallel algorithm and the scale results were
  not read.
---
<!-- pattern-ok-file: retired-citations SOTA-490 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-459: Parallelizing Linear Transformers with the Delta Rule over Sequence Length

Skimmed, not read. While filing practices on the delta rule (2026-12-10),
the arXiv v6 PDF was read as extracted text for §3.3 ("Feature map and
normalization") and Table 1, including its ablation rows, and the
"Ablations" paragraph of §4. Not read: the WY reparameterisation and
chunkwise algorithm (§3.1–3.2), the hybrid models (§3.4), the synthetic
MAD and MQAR results, the throughput figure, and every appendix. No figure
was rendered. The LIT note's takeaways on those parts come from an earlier
pass and are not checked here.

## Contribution

Not assessed from this reading. What was read is a side ablation: the
normalisation of the keys and queries that the delta rule needs, where
this paper replaces Schlag et al.'s sum normalisation with the L2 norm.

## Key insight

For the part read: the delta-rule transition I − β k kᵀ has eigenvalue 1
with multiplicity d − 1 and 1 − β‖k‖² once, so stability needs the key's
norm bounded. With an L2-normalised key and β = 1 the transition is a
projection that erases one direction and keeps the rest (§3.3).

## Assumptions

- Keys and queries are SiLU(W x) divided by its L2 norm in the main model;
  the ablation also runs 1+ELU and ReLU maps (§3.3, Table 1)
- 340M models on 15B tokens and 1.3B on 100B, the same SlimPajama subset,
  Mistral tokenizer (Table 1 caption). Seeds not stated where read

## Key results

- **Normalisation ablation** (Table 1, bottom, 340M / 15B tokens),
  L1 with 1+ELU / L2 with 1+ELU / L2 with ReLU: WikiText perplexity 31.12 /
  28.03 / 28.75; LAMBADA perplexity 55.96 / 37.62 / 43.53; average over six
  commonsense tasks 40.1 / 42.1 / 40.9; SWDE 14.5 / 23.8 / 27.2; SQuAD
  23.9 / 28.6 / 26.7; FDA 6.2 / 13.1 / 9.0
- **The main 340M DeltaNet** (L2 with SiLU, with short convolution):
  WikiText 28.24, LAMBADA 37.37, average 42.1, SWDE 26.4, SQuAD 28.9, FDA
  12.8 (Table 1). On WikiText this is slightly worse than the L2/1+ELU
  ablation row (28.03); the paper's preference for SiLU rests on other
  columns and prior work
- **At 1.3B / 100B** (Table 1): DeltaNet with convolution 16.87 WikiText,
  against 16.85 for Transformer++ and 17.22 for GLA without convolution

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | L2 normalisation of keys and queries performs much better than L1 | moderate | Table 1 ablation, 340M, one row per setting, every column in the same direction |
| C2 | SiLU is the best of the three feature maps | weak | Table 1: ReLU is worse than 1+ELU; SiLU appears only in the main row, which also differs in other ways, and is worse on WikiText |

## Method

Only §3.3 was read: k = SiLU(W_K x)/‖SiLU(W_K x)‖₂, likewise q, with the
delta-rule recurrence S ← S(I − β k kᵀ) + β v kᵀ and no output
denominator. The rest of the method was not read.

## Concepts

- **L1 (sum) against L2 normalisation of keys**: the former is Schlag et
  al.'s Eq. 29; both bound the transition's eigenvalue to [0, 1]

## Connections

It extends [LIT-900](../literature.d/LIT-900.md), whose sum normalisation it replaces (§3.3 says so
directly). Its successor with a decay gate is [LIT-137](../literature.d/LIT-137.md).

## Recommendations

- **R1** — L2-normalise the keys and queries of a delta-rule layer rather
  than sum-normalising them. *Strength:* moderate (C1)

## Bearing on the record

**[SOTA-490](../practices.d/SOTA-490.md)** (L2-normalise a delta-rule layer's keys and queries, no
output denominator): evidence. The Table 1 ablation is the source of its L2
half. That practice also cites [LIT-900](../literature.d/LIT-900.md) for the denominator half.

**[SOTA-135](../practices.d/SOTA-135.md)** (gated delta rule): background. The recurrence [SOTA-135](../practices.d/SOTA-135.md)
recommends keeps this paper's L2 normalisation; nothing read here tests the
gate.

## Limitations

- One run per ablation row as far as the paper reports, at 340M and 15B
  tokens
- The L1 row uses 1+ELU and the main model SiLU, so the L2 gain is
  measured at 1+ELU only
- Of this note: only §3.3, Table 1 and the ablation paragraph were read

## Open questions

- Does the L2 advantage hold at 1.3B, where only the L2 model was trained?
- How does the parallel algorithm handle the normalisation, and does it
  constrain it? Not read
- Do the scale results (losing to GLA on recall at 1.3B, per the LIT note)
  survive a full reading?
