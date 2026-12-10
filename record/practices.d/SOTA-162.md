---
number: 162
status: Active
formerly:
- SOTA-tmpekps6
consensus: emerging
consensus_note: >-
  Three labs ship it — DeepSeek-V3 and V4, Kimi K3, Qwen3-Next and Qwen3.8 —
  and each report names it as settled rather than arguing for it. Not
  `converged`: Olmo 3, Llama 3 and the Falcon line do not carry an MTP head,
  and no adopter ablates it. Two outside measurements exist.
  LIT-872's Table 5 at 260M active parameters is null for both MTP
  (loss 2.554 to 2.556) and DeepSeek-V3's sequential MTP (2.555).
  LIT-tmp0vi0r ran DeepSeek-style MTP (K = 3) against a next-token baseline
  at four dense sizes from 167M to 1.2B, one run each: MTP had worse
  in-domain perplexity at every size and a lower zero-shot average below
  1.2B, level at 1.2B (56.80 against 56.75). Both fit LIT-163's finding
  that the benefit grows with size. DeepSeek-V4.1-Flash (LIT-877) is the first
  adopter in the record to drop it: it omits MTP from backbone pretraining
  and drafts with a separately trained module, and gives no reason.
title: 'Train with auxiliary multi-token-prediction heads alongside next-token prediction'
version: 2
history:
- version: 2
  date: '2026-09-25'
  note: >-
    Qualified "the adoption is overwhelming" for draft heads: DeepSeek-V4's
    full report (NOTE-361) keeps MTP only as a training objective and
    never mentions speculative decoding.
tags:
- training-optimization
date: '2026-09-08'
source:
# The paper that measured it. The five model reports that ship an MTP head
# name it as settled and none of them ablates it, so they are adoption and
# live in consensus_note (ADR-017).
- LIT-163
introduced_by:
- LIT-163
implementations: []
summary: >-
  Gloeckle et al. (2024), [LIT-163](../literature.d/LIT-163.md) — predict the next n tokens through n
  independent heads on a shared trunk, as an auxiliary task rather than a
  replacement. No training-time overhead for its parallel heads, the benefit grows with model size
  and survives multi-epoch training, and the extra heads are a draft model
  you already trained.
compared_against:
- SOTA-tmp04wgh
extended_by:
- SOTA-tmp04wgh
---
<!-- inactive-ok-file: SOTA-tmp04wgh, SOTA-tmpdco7u, SOTA-tmptxr94 — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# SOTA-162: Train with auxiliary multi-token-prediction heads alongside next-token prediction

## Source

Gloeckle et al., Meta (2024), [LIT-163](../literature.d/LIT-163.md) — [ARXIV-2404.19737](https://arxiv.org/abs/2404.19737).

At each position, ask the model to predict the following **n** tokens through
n independent output heads on a shared trunk. It is an *auxiliary* objective,
not a replacement: next-token prediction stays, and the extra heads are
supervision on top of it. That framing is what keeps the change cheap.

## Why this is a design choice and not a trick

Two properties, and both are the kind that usually fail:

- **The benefit grows with model size.** Most auxiliary objectives help small
  models and wash out; this does the opposite.
- **It survives multi-epoch training**, which is where auxiliary supervision
  normally stops paying.

Reported at no overhead in training time for its parallel heads, for
code and natural language alike (DeepSeek-style sequential heads, K = 3,
cost 26% more matmul FLOPs per token and 21% lower throughput than
next-token training at 1.2B in [LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md)'s Table 5); strongest on generative benchmarks, with 13B models solving 12% more
HumanEval and 17% more MBPP than comparable next-token models. Small
algorithmic tasks suggest the mechanism: multi-token prediction favours
induction heads.

All of this is [LIT-163](../literature.d/LIT-163.md)'s measurement, and the recommendation is its too: the
paper proposes n heads on a shared trunk as an auxiliary loss for pretraining
and reports the size-scaling, the multi-epoch result and the HumanEval and
MBPP gains against next-token models it trained for comparison. The adopting
reports ship the head without re-measuring any of it.

## The double motive, which nobody has separated

It is sold as a *training* objective that improves the model and pays for
itself, and adopted as an *inference* mechanism — models trained with 4-token
prediction run up to **3× faster** at decode, because the extra heads are a
draft model for speculative decoding you did not have to train separately.
That argument is weaker than it sounds: heads of the same shape can be added
to a frozen model after the fact in about five GPU-hours for about 2.2× at
batch 1 (Medusa, [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md); filed as [SOTA-tmpdco7u](SOTA-tmpdco7u.md) and superseded, since EAGLE's group measured those heads at 1.76–2.07× on the same devices as its own 2.78–2.95×, [LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)), and a head that does not see the token
sampled at the previous position drafts worse than one that does (EAGLE,
[LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md): 1.9× against 2.8× on Vicuna 7B). Whether pretrained heads
draft better than post-hoc ones has one measurement, and it says a free
drafter is not a fast one by default. On three Qwen3.5 models in SGLang at
concurrency 8, the native MTP heads accepted about as many tokens as a
separately trained block drafter (τ 5.2–7.1 against 5.4–7.9) at about half
its speedup (1.2–1.7× against 1.7–3.5×) ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 11, from the
drafter's authors; the MTP configuration is not described). At 0.6B, a
FastMTP head ran at 0.44× of optimized greedy decoding ([LIT-tmpp518a](../literature.d/LIT-tmpp518a.md),
Table 3).
That mechanism is [SOTA-227](SOTA-227.md), filed under [#87](https://github.com/dmarx/anthology-of-the-sota/issues/87); when this practice was
written the record held no document for it, so the sentence above rested on
nothing a reader could follow.

Which of the two is doing the work at frontier scale is not something any
adopting report isolates. That matters for reading this practice: if you want
only the training benefit, the evidence for it is this one paper; if you want
the draft heads, the adoption is overwhelming and the training claim comes
along for free either way.

Overwhelming for the *head*, that is, not for its use as a draft. Not every
adopter says it drafts with the head: DeepSeek-V4's full report ([NOTE-361](../notes.d/NOTE-361.md))
keeps MTP only as an auxiliary loss, with its weight annealed from 0.3 to 0.1
at learning-rate decay, and never mentions speculative decoding. Which
of the other adopters' own texts state the inference use has not been
re-checked here.

DeepSeek-V4.1-Flash's separation of the two, a drafter trained after pretraining on the frozen backbone and kept in step through post-training without gradient into it, is filed as [SOTA-tmptxr94](SOTA-tmptxr94.md), Deferred for want of any comparison.

## Conditions

**Below about 1B dense parameters, do not expect it to help.** Standard
sequential MTP (K = 3, λ = 1.0) gave worse in-domain perplexity than
next-token training at every size from 167M to 1.2B, and a lower zero-shot
average below 1.2B, level there ([LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md), Table 3, one run each), at
26% more matmul FLOPs per token. A lighter weight was swept only at 332M and
on training loss (its Figure 5). That fits [LIT-163](../literature.d/LIT-163.md)'s finding that the
benefit grows with size; it does not locate where it starts. If you do train
MTP heads that share the output head, [SOTA-tmp04wgh](SOTA-tmp04wgh.md) is [LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md)'s
instruction for which part of their gradient to keep, at `Proposed`.

## Filed late, and the reason is the same as the deduplication one

Five model reports in this record ship an MTP head and each mentions it as
settled. A step everyone agrees on generates no argument, so nothing prompted
a practice — the registry was missing nodes at the too-obvious end as well as
the too-new end.

## Known implementations

- DeepSeek-V3 and V4, Kimi K3 (fine-tuned into an EAGLE-3-style single-layer
  draft model), Qwen3-Next, Qwen3.8-27B.
- Against, by silence: Olmo 3, Llama 3, the Falcon line.
