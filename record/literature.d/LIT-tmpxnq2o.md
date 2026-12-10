---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with §2 and §4 checked for the reporting recommendation; not read through, and the skim is on record as NOTE-tmpvmk1i
title: 'The Efficiency Misnomer'
version: 1
tags:
- analysis-and-evaluation
- inference-optimization
- systems-optimization
- model-architecture
date: '2026-12-10'
published: '2021-10-25'
arxiv: '2110.12894'
first_author: 'Dehghani'
keywords:
- 'model efficiency'
- 'cost indicators'
- 'FLOPs'
- 'parameter count'
- 'throughput'
- 'latency'
implementations: []
summary: >-
  Dehghani et al. (2021), [ARXIV-2110.12894](https://arxiv.org/abs/2110.12894). Parameter count, FLOPs and speed are each used as the measure of a model's efficiency, and papers often report only one of them on the assumption that they agree. The paper argues that they can contradict each other, that reporting one gives a partial picture, and recommends reporting all available cost indicators and confining efficiency claims to the setup that was measured.
---
<!-- inactive-ok-file: NOTE-tmpvmk1i, SOTA-tmp9sqkn — Proposed/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmpxnq2o: The Efficiency Misnomer

Mostafa Dehghani, Anurag Arnab, Lucas Beyer, Ashish Vaswani, Yi Tay (2021), *ICLR 2022* — [ARXIV-2110.12894](https://arxiv.org/abs/2110.12894)

## Key takeaways

- Claimed: researchers and practitioners often assume the common cost
  indicators (parameter count, FLOPs, speed) are correlated and report
  only a few of them.
- Claimed: the indicators can contradict one another, and incomplete
  reporting leads to partial conclusions about which model is more
  efficient.
- Claimed: parameter count is the most problematic indicator when
  architectures differ.
- Recommended: report and plot all available cost indicators rather than
  highlighting one, and narrow efficiency claims to the exact setup in
  which the models were evaluated.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

The paper surveys how efficiency is measured (parameters, FLOPs, throughput,
latency, wall-clock time) and the advantages and pitfalls of each. It notes
that speed depends strongly on hardware and implementation, so comparisons
need the hardware held fixed (§2). Its case studies show models whose
ranking flips with the indicator chosen, and parameter-matched or
compute-matched comparisons that handicap a baseline. Its closing
suggestions (§4) are to report every available indicator and to avoid
generalizing an efficiency claim beyond the setup measured.

## Standing in the record

Registered because [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md) (report an inference speedup as measured
latency or throughput with its setting, not as a proxy) named it as the
paper that argues that rule at length. On checking §4 it states an older,
broader rule rather than this one: report all cost indicators and scope the
claim to the setup, without requiring a timing, a batch size, the padding or
the one-time costs. So it is cited in that practice's body and the
practice's origin stays empty. `Deferred` because nobody has read it here,
not on merit.

The sections read while registering it are recorded as [NOTE-tmpvmk1i](../notes.d/NOTE-tmpvmk1i.md), `Skimmed`;
that is a skim and not a reading a practice can be sourced from.
