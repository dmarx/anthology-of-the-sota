---
status: Proposed
promote_when: >-
  An ablation of the warm-up alone, at a fixed draft length, on an
  unaligned diffusion drafter, with several warm-up lengths including
  none, under sampling as well as greedy decoding, on a target above 7B,
  with more than one run, by a group other than SpecDiff's. Also wanted:
  the same with a drafter aligned to the target, to show where the
  warm-up stops paying. What would not satisfy it: a hybrid drafter
  reporting a speedup over plain decoding, which does not isolate the
  warm-up.
consensus: unreplicated
consensus_note: >-
  One group (SpecDiff, LIT-tmpltvjx), two small targets, greedy only,
  single measurements, and two of the four ablation cells change the draft
  length along with the warm-up. No other paper in the record uses a
  warm-up; the aligned diffusion drafters that followed (SpecDiff-2,
  DFlash) draft from the first token.
title: "When a diffusion drafter is not aligned to the target, draft the opening of each generation with an autoregressive drafter and switch to the diffusion drafter after it"
version: 1
tags:
- inference-optimization
- generative-modeling
date: '2026-12-10'
source:
# LIT-tmpltvjx (SpecDiff) runs its unaligned 110M diffusion drafter with
# and without 100 autoregressively drafted opening tokens (Tables 2 and 4).
- LIT-tmpltvjx
introduced_by:
# SpecDiff (2024) introduces the warm-up, as "sequence initialization".
- LIT-tmpltvjx
extends:
- SOTA-227
implementations: []
summary: >-
  Christopher et al. (2024), [LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md). An off-the-shelf diffusion
  drafter that has not been aligned to its target accepts poorly at the
  start of a generation, before the prefix carries the target's style.
  SpecDiff drafts the first 100 tokens with a small autoregressive drafter
  and then switches. On 1.5B and 2.7B targets at greedy decoding, 1,024
  tokens per generation, the warm-up added 25% and 33% to the speedup in
  the two cells where the draft length was held fixed, and 17–26% where
  it was not. Without it the diffusion drafter barely beat the
  autoregressive one in three of four cells. One group, single runs.
---
<!-- inactive-ok-file: SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpnz80k: When a diffusion drafter is not aligned to the target, draft the opening of each generation with an autoregressive drafter and switch to the diffusion drafter after it

## What to do

When you use a pretrained diffusion language model as the drafter for
[SOTA-227](SOTA-227.md)'s accept-reject decoding, without aligning it to the target:

1. Keep a small autoregressive drafter that shares the target's
   tokenizer.
2. Draft the opening tokens of each generation with it (SpecDiff uses the
   first 100 of 1,024).
3. Then switch to the diffusion drafter for the rest of the generation.

If the diffusion drafter has been distilled or trained against the target,
measure before adding this; SpecDiff did not need it for the drafter it
fine-tuned.

## Why

**An unaligned drafter is weakest before the prefix carries the target's
distribution.** SpecDiff's authors explain the warm-up as exploiting "the
alignment between the prefixes used in discrete diffusion and the target
model's data distribution": the more of the target's own text the diffusion
drafter conditions on, the better it drafts, and the start of a generation
has the least ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md), §4.1). Without the warm-up, Table 4's
acceptance rates are 0.75–0.82 against 0.87–0.89 with it in Table 2, and the
paper attributes the drop to "poor acceptance rates at the beginning of the
generation" (in its discussion of Table 4).

**It is worth a quarter to a third of the speedup, in the cells that hold
the rest fixed.** SpecDiff drafts with a 110M masked-diffusion model for
GPT-2 XL (1.5B) and GPT-Neo (2.7B) at temperature 0, generating 1,024
tokens, on CNN/DM and OpenWebText ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md), Tables 2 and 4). Where the
draft length is the same with and without the warm-up (γ = 15), the speedup
over plain decoding is 6.63× against 5.32× on CNN/DM with GPT-Neo (+25%)
and 5.38× against 4.06× on OpenWebText with GPT-2 XL (+33%). In the other
two cells γ changes too (15 against 10, and 20 against 15), and the
combined change is +26% and +17%.

**Without it, most of the diffusion drafter's lead over an autoregressive
drafter goes.** The same paper's GPT-2 (86M) autoregressive drafter reaches
3.58–5.45× in the four cells. With the warm-up the diffusion drafter beats
it by 1.22–1.75×; without, by 1.07, 0.98, 1.11 and 1.50× ([NOTE-tmpbu9zk](../notes.d/NOTE-tmpbu9zk.md)'s
arithmetic from Tables 2 and 4). The authors' headline "1.45–1.75×" is the
warm-up figure.

## Conditions

**Not a clean ablation.** Two of the four cells change γ along with the
warm-up, the warm-up length is fixed at 100 and never varied, and each
cell is one measurement over 200 sampled prompts with no spread reported.

**Greedy, small targets, long generations.** Everything is at temperature
0 with targets of 1.5B and 2.7B in 32-bit precision. The warm-up is a
fixed number of tokens, so its share of a generation, and of the speedup,
grows as generations shorten; the authors say such hybrids may be
"particularly effective for shorter generations" and do not test it.

**It costs a second drafter.** Two draft models have to be held and run,
and both must share the target's tokenizer.

**Alignment removes the reason for it.** SpecDiff did not use the warm-up
for the diffusion drafter it distilled for Vicuna-33B, saying it was "not
necessary", and the aligned and target-conditioned drafters that followed
(SpecDiff-2, [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md); DFlash, [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), [SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)) draft from
the first token. Read this as a patch for the unaligned case, not as part
of diffusion drafting.

## Source

Christopher et al. (2024), [LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md) — SpecDiff, the warm-up and its
ablation.

## Known implementations

-
