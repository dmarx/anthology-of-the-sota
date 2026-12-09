---
status: Active
title: 'Gemma 3 Technical Report'
version: 1
tags:
- model-architecture
- attention-techniques
- inference-optimization
- representation-and-encoding
- adaptation-and-tuning
- multimodal-learning
- numerics-and-precision
- training-optimization
date: '2026-12-09'
published: '2025-03-25'
arxiv: '2503.19786'
first_author: 'Gemma Team'
keywords:
- 'open-weights'
- 'local-global-attention'
- 'sliding-window-attention'
- 'kv-cache'
- 'long-context'
- 'rope-base-frequency'
- 'positional-interpolation'
- 'qk-norm'
- 'knowledge-distillation'
- 'quantization-aware-training'
- 'siglip'
- 'pan-and-scan'
- 'memorization'
implementations:
- Gemma 3
extends:
- LIT-tmpycr7b
summary: >-
  Gemma Team, Google DeepMind (2025), [ARXIV-2503.19786](https://arxiv.org/abs/2503.19786). Dense 1B, 4B, 12B
  and 27B models, distilled on 2T to 14T tokens, 128K context (1B 32K).
  Five sliding-window layers of 1,024 tokens per global layer. Two ablations
  on unnamed 2B and 9B text-only models, one curve per setting and no
  error bars, show validation perplexity moving by a few hundredths
  between 1:1 and 7:1, and between windows of 512 and 4,096. KV-cache
  overhead at 32K falls from 60% of model memory with global attention only
  to under 15% at 3:1 with 1,024 windows. That figure is for a 2B, not
  the shipped 5:1, and nothing compares the layout with global attention
  on a long-context task.
extended_by:
- LIT-tmp6ag2m
---

# LIT-tmp8r12e: Gemma 3 Technical Report

Gemma Team, Google DeepMind (2025), [ARXIV-2503.19786](https://arxiv.org/abs/2503.19786), v1 submitted 25
March 2025 (the version read; the PDF is dated 12 March). Sixteen co-first
authors and a long alphabetical list. Weights released. Ten pages of text,
then references, contributors and a six-page appendix of tables.

## Key takeaways

- **The family** (§2, Table 1): 1B, 4B, 12B and 27B dense decoders, with
  698M, 3.2B, 10.8B and 25.6B non-embedding parameters. A 417M SigLIP
  encoder is shared and frozen in the three larger models. GQA, pre-norm
  and post-norm RMSNorm, and QK-norm in place of Gemma 2's logit
  soft-capping. Pretrained with distillation on 2T, 4T, 12T and 14T
  tokens. The tokenizer is Gemini 2.0's, given as 262k entries in §2.2 and
  256k in Table 1's caption
- **The attention layout** (§1, §2): five local sliding-window layers per
  global layer, starting with a local one, and a window of 1,024 tokens.
  Gemma 2 ([LIT-tmpycr7b](LIT-tmpycr7b.md)), whose pretraining recipe this one says it
  follows, used 1:1 with a window of 4,096. Global layers use RoPE base
  1M, local layers keep 10k
- **Context extension** (§5.3): pretraining at 32K, then scaling the 4B,
  12B and 27B to 128K "at the end of pre-training" with positional
  interpolation ([LIT-192](LIT-192.md)'s method) applied to the global layers, factor 8,
  which "we find ... to work well in practice". No other factor is shown.
  The 1B stays at 32K
- **Local:global ratio** (§5.2, Figure 3): validation perplexity at 1:1,
  3:1, 5:1 and 7:1 on a "2B" and a "9B" text-only model, reported as a
  difference from 1:1 on an axis of ±0.1. From the plot, every point is
  within about 0.03 of zero. The 2B rises to about +0.03 at 7:1, and both
  sit near −0.02 at 5:1. "Minimal" is the paper's word. One curve per
  model, no error bars, and no token count, context length or
  architecture is given for either model
- **Window size** (§5.2, Figure 4): windows of 512 to 4,096 on a 2B at
  1:1 and at 3:1 (the caption says "1:1 and 1:3", the legend "L:G=1:1" and
  "L:G=3:1"), as a difference from the 1,024 window. Every point is within
  0.02. The 3:1 model at 512 is about −0.02. The paper does not say which
  sign is better, so the plot does not say whether the shorter window was
  better or worse. The shipped 5:1 ratio is not in this ablation
- **KV-cache memory** (§5.2, Figures 5 and 6): for a 2B at a 32K prefill,
  global attention only adds 60% to the model's memory, and "1:3" with
  1,024 windows less than 15%. Gemma 2's 1:1 with 4,096 windows sits
  between. Figure 6 is "computed", not measured, for the 2B at 5:1 with
  1,024 windows against global only. Read from the plot, about 1.2 GB
  against about 7 GB at 128K
- **The released models' caches are larger than the ablation suggests**
  (Table 3): at 32K, adding the KV cache raises the bf16 footprint from
  2.0 to 2.9 GB (1B), 8.0 to 12.7 (4B), 24.0 to 38.9 (12B) and 54.0 to
  72.7 (27B). That is 35% to 62% of the bf16 weights. The caption says the
  cache is "quantized in 8 bits", which, if it applies to the cache, makes
  a bf16 cache twice as large. The paper does not reconcile these numbers
  with Figure 5's "less than 15%"
- **Long context** (Table 15, single evaluations, no baseline): RULER and
  MRCR at 32K and 128K. At 128K, RULER is 51.7, 80.7 and 72.9 for the 4B,
  12B and 27B PT models and 46.8, 57.1 and 66.0 for IT; at 32K the IT
  models score 61.4, 80.3 and 91.1. No Gemma 2 or global-only model is
  evaluated. Figure 7 shows average perplexity from 16K to 512K before and
  after the long-context stage. The paper: the models "generalize to 128K,
  but rapidly degrade as we continue to scale"
- **Teacher size** (§5.4, Figure 8): a student distilled from a small and
  from a large teacher, perplexity difference against training tokens. The
  small teacher is better to about 20–30B tokens and the large one after,
  by about 0.007 at 300B read from the plot. Student and teacher sizes are
  not given. One pair of runs
- **Vision** (§5.5, Tables 7 and 8): encoder resolution 256, 448, 896 on a
  "short schedule 2B": DocVQA 31.9, 45.4, 59.8. Pan & Scan, an
  inference-time crop-and-encode, adds 8.2 to 17.0 points on DocVQA and
  InfoVQA. The text calls Table 8 "our 27B IT model" and the caption a
  "pre-trained checkpoint"
- **Results** (Table 6, IT, zero-shot, internal harness): 27B against
  Gemma 2 27B, MMLU-Pro 67.5 against 56.9, MATH 89.0 against 55.6,
  LiveCodeBench 29.7 against 20.4. Chatbot Arena Elo 1338 against 1220,
  marked "preliminary" (Table 5)
- **Memorization** (§6, Figure 9): exact and approximate (within 10% edit
  distance) memorization from 50-token prefixes is lower than every
  earlier Gemma and Gemini model plotted. Approximate memorization is
  about 24× exact. No personal information was found in memorized outputs

## Standing in the anthology

**Filed as the report that measures the local:global layout it ships,
weakly** ([DP-005](../../docs/design-principles.md#dp-5)). Unlike most model reports, it ablates its main
architectural change: the ratio, the window and the memory each have a
figure. The ablations are validation perplexity on 2B and 9B text-only
models, one curve per setting with no seeds, on an axis where the whole
effect is a few hundredths. The memory figures are computed or for a 2B.
Nothing compares 5:1 with 1,024 windows against global attention on a
long-context task. So the evidence is that the layout costs little
short-context perplexity at 2B to 9B and saves a computable amount of
cache, not that it holds long-context quality.

**The window comes from Longformer** ([LIT-033](LIT-033.md)), which the report cites for
"local sliding window self-attention". Longformer gave each layer a window
plus a few task-chosen global tokens. Gemma 3 makes whole layers global
instead, and reaches long range through one layer in six.

**It combines every feature [LIT-801](LIT-801.md) found costly for long-context
extension**: GQA, sliding-window layers, QK-norm and post-norm. [LIT-801](LIT-801.md)
measured GQA and windows together costing about 9 HELMET points at 32K
over windows alone, at 7B with 4K windows at 3:1. Gemma 3 ships that
combination at a 1,024 window and 5:1, extends from 32K to 128K, and gets
RULER 128K of 72.9 (27B PT). There is no comparison model, so that is not
evidence against [LIT-801](LIT-801.md). It is a released model with all four features
and no reported cost, because nothing was measured that would show one.

**Two RoPE bases, one per layer type.** The global base rises from 10k to
1M and the local base stays at 10k. This is the base-raising that [LIT-210](LIT-210.md)
proposes truncation in place of, applied only to the layers that see long
range. Keeping the local base small also meets [LIT-208](LIT-208.md)'s condition that
the local layers stay local. Neither paper is cited and the split is not
ablated. Gemma 4 ([LIT-tmp6ag2m](LIT-tmp6ag2m.md)) keeps the same bases and the same 5:1, and
adds p-RoPE on the global layers.

**What the abstract says that the body does not** ([DP-010](../../docs/design-principles.md#dp-10)). "Gemma3-27B-IT
comparable to Gemini-1.5-Pro across benchmarks": in Table 6 it is below on
seven of ten rows (GPQA Diamond 42.4 against 59.1, SimpleQA 10.0 against
24.9), level on Bird-SQL and above on MATH and HiddenMath. "Gemma3-4B-IT
competitive with Gemma2-27B-IT": it is below on six of nine rows (MMLU-Pro
43.6 against 56.9) and above on FACTS, MATH and HiddenMath. §1's 128K
"without reducing performance" has no comparison with a shorter context;
from 32K to 128K the 27B IT RULER falls from 91.1 to 66.0. The abstract
attributes the KV saving to the ratio and the window. The memory figure
for the ratio that ships is computed, and the 60% and 15% are for a 2B
with global attention only and at 3:1.

**Read in full: [NOTE-tmpmss6w](../notes.d/NOTE-tmpmss6w.md).**
