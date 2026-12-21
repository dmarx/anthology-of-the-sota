---
number: 504
status: Deferred
formerly:
- SOTA-tmp66uim
promote_when: >-
  A quality evaluation of a checkpoint made this way against the same
  model's bf16 weights and against a post-training quantization of the same
  weights into the same format (GPTQ, SOTA-185, or round-to-nearest), on the
  same benchmarks, with the gap stated per format. Stronger: the same
  fine-tune run with hard labels instead of the unquantized model's
  probabilities, to show that the distillation targets matter. What would
  not satisfy it: more memory footprints, which measure the format rather
  than the recipe; another report saying it ships QAT checkpoints "with
  minimal impact on quality"; or a quantized model compared only with other
  models.
consensus: unassessed
consensus_note: >-
  One lab, two generations, and no quality number in either: Gemma 3
  (LIT-868) states the recipe and Gemma 4 (LIT-864) ships it, and both
  measure memory only. DeepSeek-V4 (LIT-139) also runs quantization-aware
  training after pretraining, folded into its post-training rather than as a
  separate fine-tune of a finished checkpoint, and reports no quality cost
  either. Adoption, not evidence (DP-005). The QAT literature that would
  carry the claim (Jacob et al. 2018, and the LLM-specific distillation
  variants) is not in the record, so the field has not been assessed.
title: "To ship a low-bit checkpoint of a finished model, fine-tune it briefly with quantization-aware training against the unquantized model's probabilities"
version: 1
tags:
- numerics-and-precision
- inference-optimization
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-868 (Gemma 3) states the recipe: about 5,000 steps, the unquantized
# checkpoint's probabilities as targets, data matched to pre- and
# post-training, three formats chosen for open inference engines. LIT-864
# (Gemma 4) ships the same kind of checkpoint in two other formats and
# extends QAT to the encoders. Neither evaluates a quantized model.
- LIT-868
- LIT-864
introduced_by:
# QAT itself is Jacob et al. (2018), not in the record. The form filed
# here, a short distillation fine-tune of a finished model into the formats
# engines load, is first stated in the record by Gemma 3.
- LIT-868
implementations:
- Gemma 3 (per-channel int4, per-block int4, switched fp8)
- Gemma 4 (mobile int2/int4 weights with int8 activations; Q4_0)
summary: >-
  Gemma 3 ([LIT-868](../literature.d/LIT-868.md)) makes its released low-bit checkpoints by fine-tuning
  each finished model for about 5,000 steps with quantization-aware
  training, using the unquantized model's probabilities as targets, in the
  formats llama.cpp-style engines load; Gemma 4 ([LIT-864](../literature.d/LIT-864.md)) ships the same
  kind of checkpoint. Neither report evaluates a quantized model, so this is
  a recipe on record, not a measured one.
---
<!-- pattern-ok-file: retired-citations SOTA-160, SOTA-234, SOTA-479 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-504: To ship a low-bit checkpoint of a finished model, fine-tune it briefly with quantization-aware training against the unquantized model's probabilities

## What to do

When you release or deploy a trained model in a low-bit format, do not only
round its weights after training. Take the finished checkpoint and continue
training it for a short run with the quantizer in the forward pass
(quantization-aware training), and use the unquantized checkpoint's output
probabilities as the targets, so the quantized model is distilled from the
model it replaces:

1. Choose the formats the inference engines you target actually load.
   Gemma 3 picked per-channel int4, per-block int4 (blocks of 32) and
   switched fp8, "based on the most popular open source quantization
   inference engines (e.g. llama.cpp)" ([LIT-868](../literature.d/LIT-868.md), §2.3).
2. Fine-tune "for a small number of steps, typically 5,000", one run per
   format ([LIT-868](../literature.d/LIT-868.md), §2.3).
3. Use the bf16 checkpoint's probabilities as the targets, and "adapt the
   data to match the pre-training and post-training distributions" ([LIT-868](../literature.d/LIT-868.md),
   §2.3), so the short run does not shift what the model knows or how it
   answers.
4. Ship the quantized checkpoints beside the raw one.

## Why

**This is a third route between the two the record already has.** [SOTA-234](SOTA-234.md)
fixes the low-bit format before pretraining and never holds a
high-precision checkpoint; [SOTA-185](SOTA-185.md) and [SOTA-163](SOTA-163.md) quantize a finished model
with no training at all. A short QAT fine-tune keeps the finished model,
like the second, and lets the weights adapt to the format, like the first,
at the cost of a few thousand steps per format. The distillation targets are
what make it cheap to run without the original training data's labels: the
teacher is the model being compressed.

**What the papers show is the footprint, not the quality.** Gemma 3
([LIT-868](../literature.d/LIT-868.md), Table 3) reports the 27B at 54.0 GB in bf16 against 14.1 GB in
per-channel int4, 15.3 GB in per-block int4 and 27.4 GB in switched fp8, and
the 1B at 2.0 against 0.5, 0.7 and 1.0 GB; with an 8-bit KV cache at 32K
tokens the 27B goes from 72.7 to 32.8 GB in int4. Gemma 4 ([LIT-864](../literature.d/LIT-864.md), Table 3)
ships the same kind of checkpoint in two different formats, "mobile"
int2/int4 per-channel weights with int8 activations and blockwise Q4_0, and
reports E2B at 4.6 against 0.8 and 31B at 64.0 against 19.2 (the table's
unit is given as Gb). It adds a per-block scalar scale so that activations
fit fp16, and applies QAT to the encoders too: the 150M vision encoder at
W8A8 halves its forward-pass memory, 400 MB to 200 MB, and the audio
encoder's on-disk size falls from 390 MB in Gemma 3n to 87 MB, the latter
together with a 55% parameter cut ([LIT-864](../literature.d/LIT-864.md), §2.5). Those are measurements of
the formats. Gemma 4's claim that this comes "with minimal impact on
quality" ([LIT-864](../literature.d/LIT-864.md), §1) has no number behind it: no quantized model is
evaluated anywhere in either report.

## Conditions

**Unmeasured, which is why it is Deferred.** Neither report compares the
QAT checkpoint with the bf16 model, with a post-training quantization into
the same format, or with a fine-tune on hard labels. The record therefore
cannot say how much quality the fine-tune buys over rounding, or how much it
leaves behind against bf16.

**The recipe is Gemma 3's alone.** The step count, the distillation targets
and the matched data are stated only in [LIT-868](../literature.d/LIT-868.md). Gemma 4 says its quantized
models are "trained with quantization-aware training" and gives none of
them, so whether its recipe is the same is not known.

**It assumes a finished model and its training distribution.** Matching
the fine-tune's data to pre- and post-training needs access to something
like both. A third party quantizing someone else's release has the
checkpoint and not the data.

**The KV cache is a separate decision.** Gemma 3's footprints quantize the
cache to 8 bits in every column, independent of the weight format. Learning
a low-bit cache with QAT, and keeping the local-window cache at higher
precision, is [SOTA-479](SOTA-479.md).

**Training tokens and later quantization interact.** [SOTA-160](SOTA-160.md) records that
post-training quantization damage grows with pretraining tokens; whether a
short QAT fine-tune recovers that damage, and how far, is untested here.

## Source

Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3, §2.3 and Table 3, the recipe.
Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md) — Gemma 4, §2.5 and Table 3, the formats and the
encoders.

## Known implementations

- Gemma 3 (per-channel int4, per-block int4, switched fp8)
- Gemma 4 (mobile int2/int4 with int8 activations; Q4_0)
