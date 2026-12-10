---
status: Superseded
# inactive-ok: SOTA-229 — the successor, a Proposed practice; the retirement names it on purpose
superseded_by: SOTA-229
status_note: >-
  A drafter that also reads the token sampled at the previous position
  (EAGLE and its successors) ran 1.4–1.6× faster than Medusa's heads on the
  same devices at temperature 0, for a training bill of the same order, and
  is exact under sampling. The tree verification this practice introduced
  is carried forward by every successor and is not what is retired. The
  input that makes the difference is filed on its own as SOTA-tmpqcpjv.
consensus: contested
consensus_note: >-
  Two groups ran Medusa's heads: their authors (LIT-tmpjf0g5) and EAGLE's
  (LIT-tmptzjb3, official weights at default settings), and both measured a
  wall-clock gain at batch 1. The dispute is whether this is the drafter to
  use. EAGLE (LIT-tmpxdztf) argues in print that heads which cannot see the
  token sampled in between are its limit, and EAGLE-2 measures Medusa below
  EAGLE, EAGLE-2 and Hydra on the same devices. Both measurements of the
  comparison come from EAGLE's group; Medusa's authors run no EAGLE-style
  drafter. Support in TensorRT-LLM and Hugging Face TGI is adoption, not a
  measurement (DP-005), and drafters published since compare against
  EAGLE-3 rather than Medusa.
title: "Draft with decoding heads trained on the frozen target's last hidden state, and verify a pruned tree of their guesses exactly"
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
- attention-techniques
- model-architecture
date: '2026-12-10'
source:
# LIT-tmpjf0g5 (Medusa) is the method and the only ablation of its parts:
# heads, Cartesian tree, pruned tree, joint training (Table 3), and the
# frozen-backbone speedups (Figure 3a). LIT-tmptzjb3 (EAGLE-2) is the only
# outside run of Medusa's released heads against plain decoding, which both
# replicates a gain and measures it below the alternatives.
- LIT-tmpjf0g5
- LIT-tmptzjb3
introduced_by:
# Medusa (2024) first stated the instruction: heads on a frozen target,
# trained after the fact, verified as a tree. The heads descend from Stern
# et al.'s blockwise parallel decoding (2018), not in the record, and the
# tree from SpecInfer (LIT-tmpudcfc).
- LIT-tmpjf0g5
extends:
- SOTA-227
contested_by:
# LIT-tmpxdztf argues the design's limit (no sampled token) and ablates it
# on its own drafter; LIT-tmptzjb3 runs the comparison on the same devices.
- LIT-tmpxdztf
- LIT-tmptzjb3
implementations:
- github.com/FasterDecoding/Medusa
- TensorRT-LLM
- Hugging Face TGI
summary: >-
  Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa. Put K one-layer heads on the
  frozen target's last hidden state, head k guessing the token k+1 ahead,
  and verify a tree of their top guesses, pruned to 64 nodes, in one target
  pass under [SOTA-227](SOTA-227.md)'s rule. 2.18× and 2.33× at batch 1 on Vicuna-7B and
  13B after five GPU-hours of training; EAGLE's group measured the released
  heads at 1.76–2.07× against 2.78–2.95× for EAGLE on the same devices.
  Superseded by drafters that also read the sampled token.
extended_by:
- SOTA-tmpf5nsz
---
<!-- inactive-ok-file: LIT-tmpudcfc, SOTA-229, SOTA-tmpf5nsz, SOTA-tmpo8yhr, SOTA-tmpqcpjv — Proposed; SOTA-229 is named as the successor and SOTA-tmpo8yhr as related work -->

# SOTA-tmpdco7u: Draft with decoding heads trained on the frozen target's last hidden state, and verify a pruned tree of their guesses exactly

## What to do

This is the instruction as Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)) states it, at the level
that keeps the served model unchanged (Medusa-1). It is retired: read
"What replaced it" before following it.

1. Add K heads (Medusa uses five) to the target. Each is one feed-forward
   layer with a SiLU and a residual connection, reading the target's last
   hidden state h_t. Head k predicts the token at t+k+1. Initialise its
   output matrix from the target's LM head and its inner layer at zero, so
   every head starts as the next-token head.
2. Train only the heads, the target frozen (Medusa quantises it to 4 bits
   for the purpose), with loss weights decaying by depth, on data that
   matches the target's outputs: its own SFT set, or conversations the
   target regenerates from public prompts.
3. Build a candidate tree from each head's top guesses. Do not use the full
   Cartesian product: measure each head's top-i accuracy on a calibration
   set and add nodes greedily by estimated acceptance up to a budget (64
   nodes, depth 4 in the paper).
4. Verify the whole tree in one target pass under an attention mask that
   lets each node see only its ancestors, with position indices set by
   depth. The same pass yields the next h_t, so the heads draft the next
   block with no extra serial pass.
5. Accept with [SOTA-227](SOTA-227.md)'s rule, or greedily at temperature 0. That is what
   makes the output the target's.

## Why it worked

**The target's top hidden state carries a usable guess at several tokens
ahead, and a tree turns a weak guess into many chances.** [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)'s
Table 3 attributes about 1.5× to the heads alone, 1.9× with a Cartesian
tree, and 2.2× with the tree pruned by measured head accuracy. Its Figure 4
has the pruned 64-node tree accepting more tokens per step than random dense
trees of 256 nodes. Most of the gain is in the tree, and the heads only have
to be right somewhere in it. The table's values are approximate and its
setting is not stated.

**The drafting is free in serial terms.** All K heads read the same h_t,
which the target computes anyway, so [SOTA-227](SOTA-227.md)'s drafting term `gamma*c`
becomes nearly zero. What is paid is a wider verify pass: the 64-node tree
cost 1.18–1.27× a plain decoding step at 7B–33B ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Table 1,
measured with Medusa-2's heads).

**It is cheap.** Medusa-1 on Vicuna-7B trained in about five hours on one
A100 PCIe on 60k ShareGPT samples, and reached 2.18× on Vicuna-7B and 2.33×
on Vicuna-13B on MT-Bench at batch 1 ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Figure 3a). The
baseline is the default Hugging Face implementation; the GPU, temperature
and acceptance rule of these numbers are not stated, and each is one run.

## What replaced it

**A drafter that knows which token was sampled.** Medusa's heads all read
h_t, so head 2 does not know what was sampled at t+1 and has to hedge over
every possibility. EAGLE ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)) makes that the diagnosis: it puts
Medusa's draft accuracy at about 0.6 against its own 0.8, and in its own
ablation feeding the drafter the sampled token takes Vicuna-7B from 1.9× to
2.8×. Its Medusa speedups are copied from Medusa's report, not run, so on
their own they compare nothing. That input is filed as [SOTA-tmpqcpjv](SOTA-tmpqcpjv.md), whose cleanest comparison, the same inputs with the token unshifted, is about 2.1× against 2.75×.

**Measured on the same devices, it is faster.** EAGLE-2 ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)) runs
Medusa's officially released heads at default settings beside EAGLE and
EAGLE-2, at temperature 0, averaged over six tasks (Table 1). On Vicuna-7B
Medusa reaches 1.76× (τ 2.40), the same as standard speculative sampling
with a 68M drafter (1.76×), against Hydra's 2.55×, EAGLE's 2.78× and
EAGLE-2's 3.39×. On Vicuna-13B it is 2.07× (τ 2.44) against 2.69×, 2.95× and
4.04×. Single runs, hardware not stated, and which training level the
released heads are is not said. This is the replication of Medusa's gain
over plain decoding, and it is lower than Medusa's own 2.18–2.33×.

**For about the same training bill.** EAGLE's drafter is one decoder layer
trained in 1–2 days on one RTX 3090 node for 7B–33B targets
([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)), against Medusa-1's five A100-hours; neither needs a second
served model. The cheapness that motivated Medusa no longer distinguishes
it.

**And it is exact where Medusa's default is not.** EAGLE and EAGLE-2
compare Medusa at temperature 0 only, because its shipped acceptance rule
"does not guarantee lossless" output under sampling ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)).

The line continues in [SOTA-229](SOTA-229.md), which keeps the drafter on the target's
features and the tree, and reports about 1.4× over EAGLE-2. That is the
practice to follow when training a drafter. The tree verification step
above is not what is retired: every successor verifies a tree.

## Conditions

**Exact only with [SOTA-227](SOTA-227.md)'s rule or greedy decoding.** Medusa's own
"typical acceptance" accepts a drafted token when the target gives it
probability above min(ε, δ·exp(−entropy)), and always takes the greedy
token first, so at any temperature above 0 it is not the target's sampler.
It was measured once: Medusa-2 Vicuna-7B, two MT-Bench categories,
temperature 0.7, values plotted only ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Figure 5). It is not
part of this practice. How the exact rule runs over a tree of candidates is
not described in the paper.

**Medusa-2 is a different trade and is not this practice.** Training the
heads jointly with a QLoRA on the backbone raises the speedup to 2.35–2.83×
across four 7B–33B chat models ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Table 1), but the served
model is then a fine-tune. Its quality was checked by one GPT-4-judged
MT-Bench average per model (−0.14 to +0.05), and without the paper's recipe
the joint training dropped Vicuna-7B from 6.17 to 5.925 (Table 2, one run).
The instruction here keeps the target frozen. Medusa-2's recipe is filed as [SOTA-tmpf5nsz](SOTA-tmpf5nsz.md), a Proposed practice of its own, for when the served model may change.

**Batch 1 only.** Every measurement is at batch 1. Above it [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)
offers a simulation (Appendix G), built on a logarithmic fit of one plot
with the verify cost left out, that predicts the gain falls past 64
candidates and may turn negative above batch 32. That is the same direction
[SOTA-227](SOTA-227.md) records for 60-token trees in SGLang.

**What would reopen it.** The one property the successors lack is that
Medusa's heads add no serial pass at all. [SOTA-tmpo8yhr](SOTA-tmpo8yhr.md) holds a one-pass
drafter up under load where EAGLE-3's large tree collapses, and no paper in
the record runs Medusa-style heads under load or against a one-pass
diffusion drafter at matched data. A serving-engine comparison at batch
above 1, against an EAGLE-style drafter trained on the same data, in which
the heads win, would be the result. A further copied speedup, or a run at
batch 1 against plain decoding, would not.

**Not a refinement of [SOTA-162](SOTA-162.md).** That practice trains multi-token heads
during pretraining; these are added after the fact to a frozen model. The
heads have the same shape, and whether pretrained heads draft better than
post-hoc ones is untested in the record.

## Source

Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa. Li et al. (2024), [LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md) —
EAGLE-2, the outside run. Contested by Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) —
EAGLE. The reading is [NOTE-tmp0b84m](../notes.d/NOTE-tmp0b84m.md).

## Known implementations

- github.com/FasterDecoding/Medusa; TensorRT-LLM and Hugging Face TGI
  support it by the paper's own account, which is adoption ([DP-005](../../docs/design-principles.md#dp-5)).
