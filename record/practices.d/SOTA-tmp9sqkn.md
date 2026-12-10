---
status: Proposed
promote_when: >-
  A study that takes a set of published inference-efficiency claims stated
  as a length ratio, FLOP count or parameter share, times each method on
  stated hardware at several batch sizes, and reports how far and how often
  the measured speedup departs from the proxy. What would not satisfy it:
  another single method that reports a timing, which is compliance with the
  rule rather than evidence for it, or an argument that FLOPs are a poor
  proxy with no measurement beside it.
consensus: unassessed
consensus_note: >-
  Not assessed as a field position. Of the five papers in the record that
  raised this rule (FVT, ZeTT, dynamic tokenization, ShortGPT, Transformer
  Layers as Painters), one timed its method once with the setting
  unreported, one gave timings without saying how they were taken, and three
  reported a length ratio, a FLOP count or nothing in place of a speed. That
  is a count of omissions in one small sample, not a reading of the field.
title: 'Report an inference speedup as measured latency or throughput with its hardware, batch size and padding, and with one-time costs included; do not report a length ratio, a FLOP count or a parameter share as speed'
version: 1
tags:
- analysis-and-evaluation
- inference-optimization
date: '2026-12-10'
source:
# LIT-tmp2wjgl (ShortGPT) holds the one timing in this set that can be set
# against its own proxy: 28% of layers removed, 1.19x tokens/s measured, where
# the share predicts 1.39x.
# LIT-567 (MARLIN) shows the same method's speedup moving from about 3.9x to
# 1.5x with batch size alone, which is why the batch has to be stated.
- LIT-tmp2wjgl
- LIT-567
# introduced_by is empty on purpose (ADR-053). The rule is the record's,
# written as a recommendation in the reading notes of LIT-tmpnfi8d,
# LIT-tmph0tqc and LIT-tmpp6nq0 because each paper lacked it. The Efficiency
# Misnomer (LIT-tmpxnq2o) was checked: its §4 recommends reporting all cost
# indicators and scoping a claim to the setup measured, a broader rule that
# asks for no timing, batch, padding or one-time cost, so it is cited in the
# body and not named as the origin.
introduced_by: []
implementations: []
summary: >-
  A speedup claimed from shorter sequences, fewer FLOPs or fewer parameters
  is a prediction, and the measurements the record holds say it is a poor
  one. Removing 28% of a model's layers bought 1.19× tokens per second, not
  the 1.39× the share predicts ([LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md)), and one quantization kernel's
  speedup ran from about 3.9× to 1.5× with batch size alone ([LIT-567](../literature.d/LIT-567.md)). So time
  it, and say on what hardware, at what batch and how inputs were padded, and
  count the one-time cost of making the faster model.
---
<!-- inactive-ok-file: LIT-tmpxnq2o, SOTA-340, SOTA-470, SOTA-tmpkz4zb — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp9sqkn: Report an inference speedup as measured latency or throughput with its hardware, batch size and padding, and with one-time costs included; do not report a length ratio, a FLOP count or a parameter share as speed

## What to do

When a paper, a model card or a practice claims a method makes inference
faster:

1. **Time it.** Wall-clock latency per request, or throughput in tokens or
   examples per second, against the unmodified model on the same stack.
2. **State the setting the number belongs to**: hardware, batch size or
   concurrency, sequence lengths, padding scheme, precision and the serving
   engine. A speedup with none of these attached cannot be reproduced or
   transferred.
3. **Count the one-time costs** that make the faster model: a hypernetwork
   trained to produce the new embeddings, a calibration pass, a distillation
   run. Report them beside the speedup, not inside it.
4. **Report a length ratio, a FLOP count or a parameter share as what it
   is**, a proxy, and never in the sentence that says "faster".

## Why

**The proxy over-predicts, in the one case in the record that has both.**
[LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) removed 9 of Llama2-7B's 32 layers from a GPTQ 4-bit model and
measured 4331 against 5147 tokens/s, 1.19× (Table 4). A model with 23 of 32
layers does 72% of the per-layer work, which predicts 1.39×. The conclusion's
"reducing computational requirements by approximately 25%" is the parameter
share, and the timing a page earlier says less. The paper gives neither the
batch size nor the sequence length for that timing, and 8×A100 is the only
hardware it names. It is one configuration, so the size of the shortfall is
not general; the direction is what the rule rests on.

**The same method's speedup depends on the batch.** [LIT-567](../literature.d/LIT-567.md)'s 4-bit
kernel holds about 3.9× over FP16 up to batch 16–32 on an A10 and decays
toward 1.5× at 128, and end-to-end in vLLM runs 2.3–3.2× at batch 16 or below
and 1.1–1.2× at 128, as [SOTA-340](SOTA-340.md) records. A single number with no batch
attached could be either end of that range.

**The omissions the rule is for.** In the record's tokenizer and pruning
papers, the speed claim is a proxy or an undescribed timing:

- ZeTT's ">16% faster" is 1/(1−0.14) for 14% shorter sequences, computed in
  footnote 11 and never timed, with the hypernetwork's three TPU-days of
  training outside it ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)).
- Dynamic tokenization's "substantially improving inference speed" is a FLOP
  table, 14.4T to 9.7T per French MMLU sample, with the per-batch merging cost
  called "minimal" and not measured ([LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md), Table 4).
- Fast Vocabulary Transfer reports 1.07–1.40× without saying what was timed,
  on what hardware or batch, or whether inputs were padded to the fixed
  length; on LEDGAR both tokenizers average above the 128-token cap, so its
  1.21× there cannot come only from shorter inputs ([LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md), Tables 1, 5).
- Transformer Layers as Painters says a frozen model "may gracefully trade
  accuracy for latency" and measures no latency; its one example, "about
  half" the latency, sits near 0.05 of the full model's score ([LIT-tmp5deos](../literature.d/LIT-tmp5deos.md)).

Each paper says what it did. None of these is an error of fact; each is a
sentence that travels further than its measurement ([DP-010](../../docs/design-principles.md#dp-10)).

## Conditions

**This is a reporting rule, and its evidence is thin.** Two measurements
say the proxy and the batch matter; the rest is a count of omissions, which
is evidence that the rule is needed and not that following it changes a
conclusion. The `promote_when` asks for the systematic version.

**A FLOP count is still worth reporting**, as a FLOP count. It is the right
unit for training compute ([SOTA-470](SOTA-470.md)'s matched-FLOP comparisons) and a
useful upper bound on what a method can save. The rule is against calling it
speed.

**A broader rule came first.** The Efficiency Misnomer ([LIT-tmpxnq2o](../literature.d/LIT-tmpxnq2o.md))
argued that parameter count, FLOPs and speed can disagree about which model
is cheaper, that reporting one of them gives a partial picture, and
recommended reporting all of them and confining an efficiency claim to the
setup it was measured in. This practice is the narrower rule for a speed
claim: it asks for the timing itself and names what the setup must include.

**Narrower versions exist for particular methods.** For weight-only
quantization the batch dependence is a practice of its own ([SOTA-340](SOTA-340.md)). This
one is the general case. Two others filed beside it apply the rule to one family of methods each: speculative and parallel decoders, timed against an optimized plain decoder on the same stack ([SOTA-tmpcv828](SOTA-tmpcv828.md)), and attention variants that do different amounts of arithmetic, compared by latency rather than achieved TFLOP/s ([SOTA-tmpkz4zb](SOTA-tmpkz4zb.md)).

## Source

Men et al. (2024), [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) — ShortGPT, Table 4.
Frantar et al. (2024), [LIT-567](../literature.d/LIT-567.md) — MARLIN.

## Known implementations

-
