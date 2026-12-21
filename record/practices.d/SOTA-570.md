---
number: 570
status: Deferred
formerly:
- SOTA-tmpkz4zb
promote_when: >-
  A benchmark study of several attention variants that do different
  amounts of arithmetic, reporting both achieved TFLOP/s and latency (or
  throughput in tokens per second) on the same hardware and inputs, that
  shows the two metrics ranking the variants differently, ideally with a
  published comparison that drew the wrong conclusion from TFLOP/s. What
  would not satisfy it: a paper that reports latency for its own method,
  which follows the practice without showing what it prevents.
consensus: unassessed
consensus_note: >-
  Stated as a methodological argument in one paper (LIT-878, Appendix D),
  with no experiment that compares the two metrics. Kernel papers commonly
  report achieved TFLOP/s; the record has not surveyed which comparisons
  that misleads.
title: 'Compare attention variants that do different amounts of arithmetic by measured latency, not by achieved TFLOP/s'
version: 1
tags:
- analysis-and-evaluation
- systems-optimization
- attention-techniques
date: '2026-12-10'
source:
# LIT-878 Appendix D.1 gives the argument and follows it: every kernel
# comparison in the paper is reported as latency.
- LIT-878
introduced_by:
- LIT-878
implementations: []
summary: >-
  Figliolia et al. (2025), [LIT-878](../literature.d/LIT-878.md), Appendix D. Achieved TFLOP/s measures
  how close an implementation runs to the accelerator's peak for the
  operation it performs. Two attention methods that perform different
  numbers of operations cannot be ranked by it: a method that needs a
  quarter of the FLOPs can show lower TFLOP/s and still finish first.
  Report latency or throughput when the variants differ in arithmetic. An
  argument, sound, with no experiment behind it.
---
<!-- pattern-ok-file: retired-citations SOTA-419, SOTA-516 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-570: Compare attention variants that do different amounts of arithmetic by measured latency, not by achieved TFLOP/s

## What to do

When you benchmark attention implementations that compute different
things (MHA against GQA, MLA or a compressed-latent attention, dense
against sparse), report the time each takes on the same inputs and
hardware: latency per call, or tokens per second. Report achieved TFLOP/s
only to say how well each implementation uses the hardware, never to rank
methods against each other.

## Why it is Deferred

**The argument is sound.** [LIT-878](../literature.d/LIT-878.md)'s Appendix D.1 puts it this way:
TFLOP/s "are useful to compare an implementation's achieved efficiency
compared to the maximum throughput of the accelerator for a given
operation", but "it is misleading to compare TFLOPs between different
attention methods entirely, since the actual FLOP costs of the methods
are different." Its own method does a quarter of the attention arithmetic
at compression 4, so it expects "slightly lower throughput on large
accelerators than MHA" in TFLOP/s while finishing sooner: "efficiently
using a lot of flops is only useful if the FLOPs buy you something." The
same appendix makes the corresponding point about decode: MLA's higher
compute utilisation at decode "does not automatically result in victory.
Model quality and latency, not SM utilization, is the end goal."

**Nothing measures what the wrong metric costs.** [LIT-878](../literature.d/LIT-878.md) reports only
latency, so it cannot show a case where TFLOP/s would have ranked its
variants differently, and it names no published comparison that went
wrong this way. The practice is filed because the point is easy to miss
and costs nothing to follow; its promotion needs a demonstration.

## Conditions

- **Only when the arithmetic differs.** For two kernels computing the same
  operation, TFLOP/s and latency rank them identically, and TFLOP/s also
  says how much headroom is left.
- **Latency of what.** [LIT-878](../literature.d/LIT-878.md) times one attention operation on one GPU.
  A faster kernel is not a faster model: end-to-end step time or serving
  throughput, where the attention's share of the cost decides how much
  the kernel matters, is the comparison a user needs ([SOTA-419](SOTA-419.md) is the
  training-side version of that point).
- **The ordering can change with length.** [LIT-878](../literature.d/LIT-878.md)'s measured speedups
  are smallest at short sequences, where fixed overheads dominate, and
  even at 16K reach 1.6–1.7× over MHA against a theoretical 4×
  (Appendix D.1).
  Report latency across the sequence lengths you serve, not at one.

## Source

Figliolia et al. (2025), [LIT-878](../literature.d/LIT-878.md) — Compressed Convolutional Attention,
Appendix D.1. Read as [NOTE-432](../notes.d/NOTE-432.md).

The general form of this rule, for any inference-efficiency claim, is [SOTA-516](SOTA-516.md): time the method and state its setting, rather than report a FLOP count or a parameter share as speed.


## Known implementations

-
