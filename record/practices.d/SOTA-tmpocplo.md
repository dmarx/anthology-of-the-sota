---
status: Proposed
promote_when: >-
  A long-context comparison at matched parameters, data and tokens: the
  same model with every layer global against interleaved sliding-window and
  global layers, at the ratio and window that ship (5:1 and 1,024 or
  thereabouts), scored on retrieval at the deployed length (RULER, HELMET
  or MRCR at 128K) after the same extension, with more than one seed. The
  short-context perplexity ablations already in hand do not count, and
  neither does a model report that ships the layout.
title: 'Interleave sliding-window and global softmax attention layers, about one global in four to six, to shrink the KV cache; and pay for it at long context, more so with GQA'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-09'
source:
# Three controlled comparisons, each covering a different part. LIT-tmp8r12e
# ablates the ratio (1:1 to 7:1) and the window (512 to 4,096) on
# validation perplexity at 2B and 9B, and measures the cache. LIT-208
# ablates the ratio at 8B with NoPE global layers. LIT-801 is the
# long-context test against all-global layers, and it is where the cost is.
- LIT-tmp8r12e
- LIT-208
- LIT-801
introduced_by:
# GPT-3 alternated dense and locally banded layers, after the Sparse
# Transformer, without a test. Gemma 2 (LIT-tmpycr7b) is the open model
# that made the softmax-only form common, also without a test.
- LIT-035
consensus: emerging
consensus_note: >-
  Shipped by Gemma 2 (1:1, window 4,096), Gemma 3 and Gemma 4 (5:1, window
  1,024) and Olmo 3 (3:1, window 4K), and in LIT-208's 8B with NoPE
  global layers. The short-context evidence that
  the ratio barely matters is controlled but single-run. The one
  controlled long-context test (LIT-801) finds a cost, small alone and
  large together with GQA, which every adopter above also uses.
implementations:
- Gemma 2
- Gemma 3
- Gemma 4
- Olmo 3
summary: >-
  Most layers attend over a local window, and one in every few attends
  over everything. Gemma 3 ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md)) finds the local:global ratio
  moves validation perplexity by at most about 0.03 from 1:1 to 7:1 at 2B
  and 9B, and the window by about 0.02 from 512 to 4,096. Its 2B cache at
  32K falls from a 60% overhead on model memory (all global) to under 15%
  (3:1, window 1,024). The cost is at long context: in [LIT-801](../literature.d/LIT-801.md)'s 7–8B
  models, three-in-four windows cost 1.1 HELMET points after extension,
  and about 9 combined with GQA.
extended_by:
- SOTA-tmphnsqo
---

# SOTA-tmpocplo: Interleave sliding-window and global softmax attention layers, about one global in four to six, to shrink the KV cache; and pay for it at long context, more so with GQA

## Source

- Gemma Team (2025), [LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md) — Gemma 3 Technical Report, §5.2,
  Figures 3–6. Read as [NOTE-tmpmss6w](../notes.d/NOTE-tmpmss6w.md).
- Yang et al. (2025), [LIT-208](../literature.d/LIT-208.md) — Rope to Nope and Back Again.
- Bertsch et al. (2026), [LIT-801](../literature.d/LIT-801.md) — Cracks in the Foundation, §4.

## The practice

**Make most attention layers local.** A local layer attends only over the
last *w* tokens, so its cache stops growing at *w*. A global layer attends
over the whole context. Stack them in a repeating group: several local
layers, then one global. Every layer stays exact softmax attention; what
changes is how far it can see.

**The ratio and the window are cheap dials at short context.** Gemma 3
ablated both on validation perplexity ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md), Figs. 3–4). It
compared 1:1, 3:1, 5:1 and 7:1 at 2B and 9B, and every arm was within
about 0.03 of 1:1. It compared windows of 512 to 4,096 at 2B, and every
arm was within about 0.02 of 1,024. [LIT-208](../literature.d/LIT-208.md) ablated 1:1, 1:3 and 1:7 at 8B
with NoPE global layers, and 1:3 won. Order within a group did not
matter there.

**The saving is the cache.** At 32K on Gemma 3's 2B, all-global attention
added 60% to model memory, and three local layers per global with a
1,024 window added under 15% (Fig. 5). The 5:1 layout that ships is shown
only in a computed curve (Fig. 6). Gemma 2 had chosen 1:1 with a 4,096
window; Gemma 3 moved to 5:1 and 1,024, and Gemma 4 kept that.

**Raise the RoPE base on the global layers only.** Gemma 3 uses 1M on
global layers and 10k on local ones, and Gemma 4 keeps both. Neither
ablates the split. [LIT-208](../literature.d/LIT-208.md) supports the local half: a larger base on
windowed layers hurt there.

## What it costs

**Long context, measured once and controlled.** [LIT-801](../literature.d/LIT-801.md) trains 26 models
at 7–8B on identical data and extends them identically to 64K. One of its
four factors is three-in-four 4K sliding-window layers. Alone, the windows
cost about 1.1 HELMET points at 32K. Together with GQA they cost about 9.
Every model that ships this layout in the list above also uses GQA.
[SOTA-109](SOTA-109.md) carries the same warning from the other side.

**No short-context test can see this.** Gemma 3's ablations are on
validation perplexity at training length. [LIT-801](../literature.d/LIT-801.md) found that short-context
signals predict little of the post-extension outcome: pretraining loss
explains R² 0.29 of HELMET at 32K.

**Gemma 3's own long-context results are mixed.** Its 27B instruction
model scores 91.1 on RULER at 32K and 66.0 at 128K, with no all-global
model for comparison. The report says the models "generalize to 128K,
but rapidly degrade" beyond it.

## Conditions

- **Softmax in every layer.** Replacing the local layers with a linear
  recurrence is [SOTA-132](SOTA-132.md). Dropping the position encoding from the global
  layers is [SOTA-153](SOTA-153.md), and [LIT-208](../literature.d/LIT-208.md)'s 1:3 result comes from that form
- **If the model must be extended, measure early.** [LIT-801](../literature.d/LIT-801.md) finds the
  cost shows up in a short extension run early in pretraining, and does
  not wash out with more extension tokens
- **Weigh it against GQA, not on top of it.** Both save cache. The
  interaction [LIT-801](../literature.d/LIT-801.md) measured is the reason to choose consciously rather
  than take both by default
- **The window at inference can be narrower than in training, a little.**
  Gemma 2's 9B ([LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md)), trained at 4,096, scores 1.63, 1.63 and
  1.64 validation perplexity at windows of 4,096, 2,048 and 1,024, one
  model, with no timing

## What this does not say

**It does not say which ratio is best.** The perplexity ablations are
single runs inside a band of a few hundredths. [LIT-208](../literature.d/LIT-208.md)'s 1:3 and Gemma's
5:1 are both defensible on that evidence.

**It does not say the layout is free at long context.** The one
controlled long-context test says it is not.

**Longformer is not the origin of this layout.** Gemma 2 credits Longformer
([LIT-033](../literature.d/LIT-033.md)) for "interleaving local-global attentions". Longformer's global
attention is chosen tokens inside a windowed layer, not whole layers. The
layer-wise alternation goes back to GPT-3 ([LIT-035](../literature.d/LIT-035.md)), which says it
alternates "dense and locally banded sparse attention patterns in the
layers of the transformer, similar to the Sparse Transformer" ([LIT-225](../literature.d/LIT-225.md)).

## Known implementations

- Gemma 2 ([LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md)): 1:1, window 4,096, span 8,192
- Gemma 3 ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md)): 5:1, window 1,024, global base 1M
- Gemma 4 ([LIT-tmp6ag2m](../literature.d/LIT-tmp6ag2m.md)): 5:1 (4:1 in E2B), global layers with p-RoPE
- Olmo 3 ([LIT-130](../literature.d/LIT-130.md)): 3:1, window 4K
