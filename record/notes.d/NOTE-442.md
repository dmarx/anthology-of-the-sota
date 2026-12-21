---
number: 442
status: Read
formerly:
- NOTE-tmpmss6w
paper: LIT-868
title: 'Gemma 3 Technical Report'
version: 1
date: '2026-12-09'
summary: >-
  Five 1,024-token sliding-window layers per global layer, global RoPE base
  1M and local 10k, 32K pretraining extended to 128K by interpolation.
  The layout is ablated by validation perplexity only, on unnamed 2B and 9B
  text-only models, one curve per setting: every ratio from 1:1 to 7:1 and
  every window from 512 to 4,096 lands within about 0.03. The memory saving
  is computed or measured at 2B. No long-context comparison against global
  attention. Read in full at arXiv v1, appendix included, figures inspected.
---

<!-- pattern-ok-file: retired-citations SOTA-176, SOTA-500, SOTA-504 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-179 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-420 — Proposed, named as a practice this document bears on or sits beside -->
# NOTE-442: Gemma 3 Technical Report

Read in full from the arXiv v1 PDF (25 March 2025) as extracted text, with
pages 6 to 8 also inspected as images so that Figures 3 to 8 could be read.
That covers the eight sections, references, contributors and the appendix
(Tables 9 to 21). Values read off a plot are marked "about". Figure 1, the
radar plots of Figure 2 and Figure 9 were not read for numbers.

## Contribution

A family of open 1B to 27B models with image input and 128K context, and
an attention layout chosen to make that context cheap to serve: one global
layer per five sliding-window layers, with the window cut from Gemma 2's
4,096 to 1,024. Unusually for a model report, it ablates the layout. Ratio,
window and cache size each get a figure, on small text-only models.

## Key insight

**Only the global layers need to pay for long context.** A sliding-window
layer's cache stops growing at the window, so the cache at long context is
roughly the global layers' share of a full cache. At 5:1 that is one sixth.
The paper's evidence that this costs little is validation perplexity at
2B and 9B. Long-range ability then rests on one layer in six, with its
own RoPE base of 1M, stretched by interpolation from 32K to 128K.

## Assumptions

- Dense decoder-only transformer with GQA, pre-norm and post-norm RMSNorm
  and QK-norm (§2). Layer count, head count, KV-head count and model width
  are not given for any model
- The layout: local:global 5:1, the first layer local, window 1,024 (§1,
  §2). Global RoPE base 1M, local 10k (§2, §5.3)
- Pretraining at 32K, then 128K for the 4B, 12B and 27B "at the end of
  pre-training", with positional interpolation by a factor of 8 on the
  global layers (§5.3). The token count of the long-context stage is not
  given. The 1B is 32K throughout
- All pretraining uses distillation: 256 logits sampled per token, weighted
  by teacher probability, with the rest set to zero and renormalized (§2.2).
  The teacher is not named
- The ablations of §5.2 use "2B" and "9B" text-only models. The Gemma 3
  sizes are 1B, 4B, 12B and 27B, so these are not released models. Their
  tokens, context length and other settings are not given
- Every comparison is one run per arm as far as the text and figures show.
  No seeds, error bars or significance tests anywhere

## Key results

- **Ratio** (§5.2, Figure 3): validation perplexity at local:global 1:1,
  3:1, 5:1 and 7:1, as a difference from 1:1. The axis runs ±0.1. 2B:
  about +0.005, −0.02 and +0.03. 9B: about −0.01, −0.015 and −0.015. The
  paper: "minimal, even with 7-to-1"
- **Window** (§5.2, Figure 4): 2B at 1:1 and at 3:1, windows 512, 1,024,
  2,048 and 4,096, as a difference from 1,024. 1:1: about −0.003, 0,
  +0.009, +0.003. 3:1: about −0.02, 0, +0.002, +0.005. The sign convention
  is not stated. "The sliding window can be reduced significantly without
  impacting perplexity." 5:1 is not tested
- **Cache share** (§5.2, Figure 5, 2B, 32K prefill): global only adds 60%
  to model memory, "1:3" with 1,024 windows less than 15%. Read from the
  bars: model about 3.3 GB, KV about 1.7 GB (global only), 1.0 (1:1, 4,096,
  Gemma 2), 0.9 (1:1, 1,024), 0.55 (1:3, 4,096), 0.45 (1:3, 1,024). Whether
  these are measured or computed is not said
- **Cache against context** (Figure 6, "we compute"): 2B at 5:1 with 1,024
  windows against global only. About 1.2 GB against 7 GB at 128K, about
  a sixth, which is what the layer arithmetic predicts
- **Released footprints** (Table 3, 32K): adding the KV cache to bf16
  weights takes 1B 2.0 → 2.9 GB, 4B 8.0 → 12.7, 12B 24.0 → 38.9, 27B
  54.0 → 72.7. The increment is the same in every weight-format column, and
  the caption says "quantized in 8 bits"
- **Quantized checkpoints** (§2.3, Table 3; added 2026-12-10 from a
  reading of §2.3 and §6 only): each model is fine-tuned "for a small number
  of steps, typically 5,000" with quantization-aware training, using the
  non-quantized checkpoint's probabilities as targets and data adapted to
  the pre- and post-training distributions, in per-channel int4, per-block
  int4 (blocks of 32) and switched fp8. Weights only, bf16 / int4 /
  int4-blocks / SFP8: 1B 2.0 / 0.5 / 0.7 / 1.0 GB, 27B 54.0 / 14.1 / 15.3 /
  27.4 GB. No quantized model is evaluated for quality
- **Long context** (Table 15): RULER 32K / 128K for PT 4B, 12B, 27B: 67.1
  / 51.7, 90.6 / 80.7, 85.9 / 72.9. IT: 61.4 / 46.8, 80.3 / 57.1, 91.1 /
  66.0. MRCR 128K: PT 40.6, 56.9, 60.0; IT 44.6, 49.8, 59.3. The 12B PT is
  above the 27B PT on RULER at both lengths. No baseline model
- **Extension** (Figure 7): average perplexity from 16K to 512K, with and
  without the long-context stage. Without it the 12B's perplexity rises
  sharply past about 64K and the 4B and 27B flatten. With it all three fall
  to a minimum between 128K and 256K and then rise, the 12B steeply. "Our
  models generalize to 128K, but rapidly degrade as we continue to scale"
- **Teacher size** (§5.4, Figure 8): perplexity difference between a large
  and a small teacher, from about 10B to 300B student tokens. About +0.0015
  (small teacher better) until about 20B, crossing zero near 30B, about
  −0.007 at 300B. Sizes not given
- **Vision** (Tables 7, 8): encoder resolution on a "short schedule 2B",
  DocVQA 31.9 / 45.4 / 59.8 at 256 / 448 / 896. Pan & Scan: DocVQA +8.2
  (4B) and +4.8 (27B), InfoVQA +12.9 and +17.0, TextVQA +1.9 and +1.6
- **IT models** (Table 6): 27B MMLU-Pro 67.5, LiveCodeBench 29.7, GPQA
  Diamond 42.4, MATH 89.0, against 56.9, 20.4, 34.3, 55.6 for Gemma 2 27B
  and 75.8, 34.2, 59.1, 86.5 for Gemini 1.5 Pro. Arena Elo 1338 ± 8/9
  against 1220, "preliminary" (Table 5)
- **Memorization** (§6, Figure 9): total memorization below every earlier
  Gemma and Gemini model plotted (log scale). 1B memorizes less than the
  others. Approximate memorization is about 24× exact on average
- **Memorization protocol** (§6, added 2026-12-10): following Gemma 2, a
  large uniform subsample of training data across corpora, 50-token prefix
  and 50-token suffix; "approximately memorized" if within 10% edit
  distance. The 24× is "a relative increase in approximate memorization
  compared to exact memorization of roughly 24x on average"

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Raising the local:global ratio up to 7:1 costs little perplexity | weak | Figure 3: two models, one curve each, validation perplexity only, differences within about 0.03. No long-context or downstream metric |
| C2 | The window can drop to 1,024 or 512 "without impacting perplexity" | weak | Figure 4: one 2B at two ratios, neither the shipped 5:1. Sign convention unstated |
| C3 | The layout cuts KV-cache overhead from 60% to under 15% at 32K | moderate as arithmetic, weak as a claim about the shipped models | Figure 5 is a 2B at 1:1 and 3:1; Figure 6 is computed. Table 3's released models carry 35% to 62% at 32K |
| C4 | The models handle 128K | moderate | Table 15 and Figure 7, single evaluations. RULER falls from 32K to 128K in every row; no model without the layout or the extension is compared |
| C5 | Interpolation by 8 on the global layers "works well" | weak | §5.3: one factor reported, no alternative, no YaRN comparison |
| C6 | 27B IT is "comparable to Gemini-1.5-Pro across benchmarks" | weak | Table 6: below on 7 of 10 rows |
| C7 | 4B IT is "competitive with Gemma2-27B-IT" | weak | Table 6: below on 6 of 9 rows, above on MATH, HiddenMath, FACTS |
| C8 | A larger teacher is better for long training, a smaller one for short | weak | Figure 8: one student, unnamed sizes, one run per teacher |
| C9 | QK-norm can replace soft-capping | unsupported | §2: stated, citing three papers, not ablated |
| C10 | Gemma 3 memorizes less than earlier models | moderate | Figure 9: same protocol as Gemma 2's audit. Data and models all differ, so no cause is identified |

## Method

Not a method paper. The architectural content is in §2 and §5.2–5.3 and is
recorded under Assumptions and Key results.

## Concepts

- **Local:Global (L:G) ratio** — the number of sliding-window layers per
  global layer. 1:1 is Gemma 2 and 5:1 is Gemma 3. The paper's captions
  write it both ways ("1:3" for the 3:1 configuration)
- **sw** — sliding-window size in tokens
- **Global only** — every layer attends over the whole context, "the
  standard configuration used across most dense models"
- **Pan & Scan** — at inference, cut a non-square or high-resolution image
  into equal crops, resize each to 896 × 896 and encode them separately
- **Exact / approximate memorization** — a 50-token continuation that
  matches the training suffix exactly, or within 10% edit distance

## Connections

The sliding window is cited to Longformer ([LIT-033](../literature.d/LIT-033.md)), which used it with
per-token global attention rather than whole global layers. GQA is [LIT-100](../literature.d/LIT-100.md).
RMSNorm is cited to [LIT-023](../literature.d/LIT-023.md). QK-norm is credited to Dehghani et al.
([LIT-088](../literature.d/LIT-088.md)), Wortsman et al. ([LIT-155](../literature.d/LIT-155.md)) and Chameleon (not in the record).
Context extension follows positional interpolation ([LIT-192](../literature.d/LIT-192.md)). The
distillation cites Hinton et al. ([LIT-680](../literature.d/LIT-680.md)) and on-policy distillation
(Agarwal et al., not in the record). The vision encoder is SigLIP
([LIT-605](../literature.d/LIT-605.md)). The predecessors, Gemma (arXiv 2403.08295) and Gemma 2 (arXiv
2408.00118), are being filed separately. Gemma 3n ([LIT-545](../literature.d/LIT-545.md)) and Gemma 4
([LIT-864](../literature.d/LIT-864.md)) are the successors: Gemma 4 keeps 5:1 "following" Gemma 3
and the same two RoPE bases, and adds p-RoPE ([LIT-210](../literature.d/LIT-210.md)) on the global
layers.

The same layout, one global layer to several windowed ones, is in RNoPE-SWA
([LIT-208](../literature.d/LIT-208.md)) and SWAN-GPT ([LIT-209](../literature.d/LIT-209.md)), both at 1:3 and both without RoPE on the
global layers. [LIT-208](../literature.d/LIT-208.md) ablated 1:1, 1:3 and 1:7 and found 1:3 best. It
also found that a larger RoPE base in the local layers hurt, which Gemma 3
avoids by keeping 10k there. Olmo 3 ([LIT-130](../literature.d/LIT-130.md)) uses 3:1 sliding-window
layers with a 4K window. [LIT-801](../literature.d/LIT-801.md) trained 26 7B models on identical data
and found GQA with sliding windows costs long-context extension far more
than either alone.

## Recommendations

- **R1** — Interleave sliding-window and global attention layers, several
  local per global, to bound the KV cache at long context. *Topic:*
  attention-techniques. *Status:* standard in Gemma, Olmo 3 and the NoPE
  hybrids. *Strength:* moderate for the memory (arithmetic), weak for
  quality (C1, C2: perplexity only). *Applies when:* serving at contexts
  much longer than the window
- **R2** — Give the global and local layers separate RoPE bases: raise the
  global base for long context and keep the local base small. *Strength:*
  weak. Not ablated here. [LIT-208](../literature.d/LIT-208.md)'s local-base result supports the local
  half
- **R3** — When reporting a KV-saving layout, report the cache for the
  shipped configuration and a long-context score against global attention.
  *Strength:* not from this paper. It is what C3 and C4 lack

## Bearing on the record

**No practice in the record recommends the layout this paper ships.**
[SOTA-132](../practices.d/SOTA-132.md) interleaves *linear* attention with global attention at 3:1, and
its Sequence section says that Griffin and Samba put local attention in the
minority layers, the reverse of its own layouts. Gemma 3 is a third
arrangement, local attention in the majority and softmax throughout, and it
is not a linear-attention hybrid, so it is no evidence for [SOTA-132](../practices.d/SOTA-132.md).
[SOTA-153](../practices.d/SOTA-153.md) is about dropping positional encoding from the global layers of
such a hybrid. Gemma 3 keeps RoPE there with a base of 1M, so it is not an
adopter. It does respect [SOTA-153](../practices.d/SOTA-153.md)'s main condition, that the local layers
stay local: [LIT-208](../literature.d/LIT-208.md) found a larger base on the windowed layers hurt, and
Gemma 3 raises the base only on the global ones. [SOTA-176](../practices.d/SOTA-176.md) makes the window the only dial inside one layer and does
not apply. The paper is the natural source for a practice on the
sliding-window and global interleave itself. It is evidence for one, weak:
ablated, but on validation perplexity at 2B and 9B, single runs.

**[SOTA-109](../practices.d/SOTA-109.md)'s long-context condition** says GQA and sliding-window layers
together "cost long context more than the sum of their parts", from
[LIT-801](../literature.d/LIT-801.md). Gemma 3 ships both, plus QK-norm and post-norm, the four features
[LIT-801](../literature.d/LIT-801.md) found costly, and extends from 32K to 128K. Its RULER at 128K (27B
PT 72.9, IT 66.0) has no comparison model, so it neither confirms nor
contradicts [LIT-801](../literature.d/LIT-801.md). It is adoption, and a reminder that [LIT-801](../literature.d/LIT-801.md)'s windows
were 4K at 3:1 with a 4K or 8K pretraining length, not 1,024 at 5:1 with
32K.

**[SOTA-179](../practices.d/SOTA-179.md)** describes raising the RoPE base as "copied everywhere since"
Code Llama. Gemma 3 raises it only on the global layers and keeps 10k on
the local ones. That is adoption of the base-raising [SOTA-179](../practices.d/SOTA-179.md) argues
against, in a narrower form. [SOTA-179](../practices.d/SOTA-179.md) already records Gemma 4's
combination of p-RoPE with the 1M base, and Gemma 3 is where that 1M
global base first appears in the family.

**[SOTA-151](../practices.d/SOTA-151.md)** (rescale RoPE rather than fine-tune at length): Gemma 3 is an
adopter. It interpolates by 8, the factor at which [SOTA-151](../practices.d/SOTA-151.md) says uniform
interpolation "stalls ... even with fine-tuning", and Figure 7 shows its
models degrading past 128K. That fits [SOTA-151](../practices.d/SOTA-151.md)'s case for YaRN without
testing it. **[SOTA-139](../practices.d/SOTA-139.md)** (extend the context in stages): adoption, 32K then
128K, with no ablation.

**[SOTA-192](../practices.d/SOTA-192.md)** (QK-norm): adoption, replacing Gemma 2's soft-capping, with no
ablation. [LIT-801](../literature.d/LIT-801.md) reports QK-norm as the largest single cost to
long-context extension, and Gemma 3 has it.

**Distillation**: no practice in the record covers pretraining a language
model by distillation. [SOTA-420](../practices.d/SOTA-420.md) is about classifiers. Figure 8 is one run
against the folk claim that a smaller teacher is better, and §5.4 gives
no citation for that claim.

**Added 2026-12-10.** §2.3's recipe is the source of [SOTA-504](../practices.d/SOTA-504.md) (a short QAT fine-tune against the unquantized model's probabilities), filed Deferred because Table 3 measures memory only. §6's audit is one of three Gemma generations behind [SOTA-500](../practices.d/SOTA-500.md) (report approximate as well as exact memorization).

## Limitations

- The ablation models are not the released ones, and their training
  setup is not described
- One curve per setting, and differences of a few hundredths of
  perplexity with no measure of run-to-run spread
- The ratio and window ablations use only perplexity, at an unstated
  context length. Nothing tests long-range retrieval at different ratios,
  which is what the global layers are for
- The shipped 5:1 configuration is absent from the window ablation and the
  memory bar chart. It appears only in the computed Figure 6
- Table 3's cache figures (35% to 62% of bf16 weights at 32K) do not match
  Figure 5's "less than 15%", and the paper does not reconcile them. The
  caption's "quantized in 8 bits" may refer to the cache
- Ratio notation is inconsistent: "1:3" in the Figure 4 and 5 captions and
  the text, "L:G=3:1" in the Figure 4 legend
- The vocabulary is 262k in §2.2 and 256k in Table 1
- Table 8 is described as the 27B IT model in the text and as a
  pre-trained checkpoint in its caption, and it includes a 4B
- No layer counts, head counts, widths, learning rates or long-context
  token counts
- Of this note: plot values are read by eye from the PDF at page
  resolution, to about ±0.003 on Figures 3, 4 and 8 and about ±0.2 GB on
  Figures 5 and 6

## Open questions

- Does 5:1 with 1,024 windows hold long-context retrieval against global
  attention at matched size and data? RULER at 128K for a global-only twin
  would answer it
- How much of [LIT-801](../literature.d/LIT-801.md)'s GQA-and-window cost applies at a 1,024 window and
  5:1, with 32K pretraining?
- What is the released 27B's KV cache in bf16 at 32K and 128K, and why does
  Table 3 differ from Figure 5?
- Is the split RoPE base doing anything? A twin with 1M on both layer
  types, or 10k on both with YaRN, would say
