---
status: Skimmed
paper: LIT-tmpxnq2o
title: 'The Efficiency Misnomer'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for one question. Its closing recommendation is to report every available cost indicator and narrow efficiency claims to the setup measured; it does not ask for a timing, a batch size, the padding or one-time costs, so it is a broader rule than [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md)'s.
---
<!-- inactive-ok-file: LIT-tmpxnq2o, SOTA-tmp9sqkn — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpvmk1i: The Efficiency Misnomer

*What was read: the abstract, §2's definition of speed (throughput,
latency, wall-clock time), one paragraph of the platform discussion on
padding, §3.2.2 on compute-matched comparisons, §3.3 on architecture
search, and §4, Suggestions and Conclusion, in full. Not read: the
introduction beyond its first page, the other cost-indicator sections, the
case studies with their figures and tables, and the appendix. Read on
2026-12-10 to settle whether it states the instruction of [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md).*

## Contribution

From what was read: a survey of the cost indicators used to call a model
efficient, an argument with case studies that they disagree, and a short
set of reporting recommendations.

## Key insight

Parameters, FLOPs and speed measure different things, and a model can win
on one and lose on another; reporting one of them hides which.

## Key results

The case studies, which carry the paper's evidence, were not read. Two
details seen in passing:

- Speed "strongly depends on hardware and implementation, so keeping the
  hardware fixed or normalizing based on the amount of resources used is
  the key for a fair comparison" (§2).
- TPU hardware pads the length dimension to a multiple of 128, which can
  cost up to 50% memory overhead, citing Zhai et al. (2021) for a ViT
  pooling choice that changes memory cost on TPU-V3 (§2, platform
  paragraph).

## Claims

Not filled: this is a skim.

## Recommendations

As stated in the sections read:

- **R1** — Report and plot results against all available cost indicators;
  do not highlight results with one (§4).
- **R2** — Narrow efficiency claims to the exact setup in which models were
  evaluated, and avoid overgeneralized comparisons (§4).
- **R3** — When no fair matched comparison exists, make a best effort at a
  matched setup and show alternatives (§3.2.2).
- **R4** — Choose the cost indicator in an architecture search with care;
  they are not interchangeable (§3.3).

## Bearing on the record

- [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md) (report an inference speedup as measured latency or
  throughput with its setting) named this paper as arguing the rule at
  length. R1 and R2 are the broader, older rule; neither asks for a timing
  in particular, nor names batch size, padding or one-time costs. So it is
  cited in that practice's body and not as its origin. The padding
  observation above supports that practice's requirement to state the
  padding, from a memory rather than a speed measurement.

## Limitations

Not assessed beyond the sections read.

## Open questions

- Do the case studies include a model whose speed ranking flips with batch
  size? That would be direct evidence for [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md).
- Do they measure how far a FLOP-predicted speedup departs from a timed
  one, the systematic comparison [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md)'s `promote_when` asks for?
