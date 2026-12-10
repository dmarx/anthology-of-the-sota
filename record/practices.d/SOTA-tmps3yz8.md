---
status: Proposed
promote_when: >-
  A measurement from a second group of the one-pass layout against two
  passes (or a loop over blocks) at matched model, data and hardware,
  reporting training throughput and memory at stated sizes, ideally with
  the loss curves shown to agree. What would not satisfy it: another
  model trained with the layout and no comparison, which is adoption
  (DP-005), or kernel benchmarks of the attention operation alone.
consensus: emerging
consensus_note: >-
  The one measurement is the originating group's (LIT-tmpyzx4l, 20–25%,
  hardware and sizes not given for that figure). Two independent groups
  train in the same layout without measuring it: TiDAR (LIT-tmps4rqw) on a
  doubled clean-and-masked sequence in one pass, and DFlash (LIT-tmpeien5)
  with every training block packed into one sequence under a sparse
  FlexAttention mask. That is adoption, counted here and not in source.
title: 'Train a block-diffusion model in one forward pass over the noised and clean sequences concatenated under a block-causal mask, not in two passes or a loop over blocks'
version: 1
tags:
- systems-optimization
- generative-modeling
- attention-techniques
- training-optimization
date: '2026-12-10'
source:
# LIT-tmpyzx4l (Block Diffusion) states the layout (§3.2, Suppl. B.6),
# measures it against two forward passes (§6.3) and gives the FlexAttention
# kernel and its timings (Suppl. B.7).
- LIT-tmpyzx4l
introduced_by:
- LIT-tmpyzx4l
implementations:
- kuleshov-group/bd3lms
summary: >-
  Arriola et al. (2025), [LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md). Denoising a block needs the clean
  earlier blocks as context, so every block passes through the network
  twice. Do both at once: feed the noised sequence and the clean one
  concatenated, under a 2L × 2L mask in which noised tokens see their own
  block and clean earlier blocks, and clean tokens see clean tokens block-
  causally. 20–25% faster than two forward passes, with a sparse
  FlexAttention kernel up to about 5× faster than PyTorch's SDPA on the
  attention operation. One group's measurement; two others adopted it.
---
<!-- inactive-ok-file: SOTA-tmplzudb — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmps3yz8: Train a block-diffusion model in one forward pass over the noised and clean sequences concatenated under a block-causal mask, not in two passes or a loop over blocks

## What to do

When the model denoises blocks conditioned on clean earlier blocks, as a
block-diffusion LM ([SOTA-tmplzudb](SOTA-tmplzudb.md)) or a one-pass block drafter does:

1. Build the input as x_noisy ⊕ x: each block noised at its own level,
   followed by the clean sequence, 2L tokens in all.
2. Give it one 2L × 2L attention mask with three parts ([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md),
   Suppl. B.6): block-diagonal among noised tokens, so each sees its own
   block; offset block-causal from noised tokens to the clean tokens of
   earlier blocks; and block-causal among the clean tokens.
3. Run one forward pass and take the loss on the masked positions of the
   noised half.
4. Use a sparse-mask kernel rather than a dense mask: the matrix is mostly
   empty. The authors give a FlexAttention implementation.

Do not compute keys and values of the clean sequence in a first pass and
denoise in a second, and do not loop over blocks.

## Why

**Each block needs the network twice, but not two passes.** Denoising
block b needs a pass over its noised tokens, and every later block needs
block b clean as context, so a naive implementation either runs the clean
sequence first to precompute keys and values and then the noised blocks,
or loops over the B blocks. Concatenating the two and masking turns the
second pass into a wider attention operation. Block Diffusion
([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md), §6.3) reports the one-pass version "20-25% speed-up during
training relative to performing two forward passes", and attributes it to
fewer memory-bandwidth bottlenecks when the work runs through one
efficient attention kernel.

**The mask is sparse enough to be worth a kernel.** In its Suppl. B.7, a
FlexAttention kernel for the mask ran up to about 5× faster than PyTorch's
native scaled-dot-product attention on the attention operation, and about
15% faster than FlashAttention with a custom mask over a whole forward
pass, on one A5000 at L = 1,024 and batch 16. With the layout and the
kernel, the authors put training at under twice the cost of plain
diffusion training (§7).

## Conditions

**One measurement, thinly described.** The 20–25% figure gives no
hardware, model size or sequence length; only the kernel timings are on a
stated A5000. Nothing reports memory, which a 2L sequence doubles in
activations, or checks that the two implementations give the same loss.

**Adoption, not replication.** TiDAR ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md)) trains its hybrid on a
doubled sequence, a clean copy and an all-mask copy, in one pass, and
DFlash ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)) packs all of a drafter's training blocks into one
sequence under a sparse mask with FlexAttention. Neither measures the
alternative.

**It assumes the noised tokens condition on clean context.** That is the
block-diffusion objective. A full-sequence masked-diffusion model has no
clean context to concatenate, and gains nothing from this.

## Source

Arriola et al. (2025), [LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md) — Block Diffusion, §3.2, §6.3 and
Suppl. B.6–B.7. The reading is [NOTE-tmp58w8i](../notes.d/NOTE-tmp58w8i.md).

## Known implementations

- kuleshov-group/bd3lms, the authors' release.
