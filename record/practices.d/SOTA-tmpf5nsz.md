---
status: Proposed
promote_when: >-
  A second group training draft heads with the backbone and comparing,
  on one target, the full recipe against each part removed (no head
  warm-up, one learning rate, no backbone loss, ground-truth labels instead
  of the original model's distribution), with quality measured by more
  than one judged score and repeated runs, and the speedup measured against
  a drafter that leaves the model unchanged, trained on the same data, in
  the same serving stack. What would not satisfy it: another jointly
  trained drafter reporting a speedup with an unchanged benchmark average,
  which is the evidence already here.
consensus: unreplicated
consensus_note: >-
  One group (Medusa's authors, LIT-tmpjf0g5), single runs, quality from one
  GPT-4-judged MT-Bench average per model. Support for Medusa in
  TensorRT-LLM and Hugging Face TGI is adoption of the heads, not of this
  training recipe, and not a measurement (DP-005).
title: 'When you may change the served model, train the draft heads jointly with the backbone: heads first, a lower learning rate for the backbone, its own loss kept, and on self-generated data a KL to the original model'
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmpjf0g5 (Medusa) gives the recipe (§2.2.2, §2.3.2, Appendix B),
# the speedups with and without it (Figure 3a, Table 1) and the one run in
# which joint training without it lost quality (Table 2).
- LIT-tmpjf0g5
introduced_by:
# Medusa-2 (2024). The heads-first warm-up follows Kumar et al. (2022) on
# feature distortion, which is not in the record.
- LIT-tmpjf0g5
extends:
- SOTA-tmpdco7u
implementations:
- github.com/FasterDecoding/Medusa
summary: >-
  Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa-2. If the target may be
  fine-tuned along with its draft heads, train both together, but train the
  heads alone first, give the backbone a quarter of the heads' learning
  rate, keep the backbone's own language-model loss in the objective, and
  when the data is the model's own generations make that loss a KL to the
  original model. 2.18× → 2.83× at batch 1 on Vicuna-7B, MT-Bench within
  −0.14 to +0.05 on four models. Joint training without the recipe cost
  6.17 → 5.925 in one run. The served model is a fine-tune.
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmpdco7u — Proposed/Superseded; cited as related work, its status noted where it bears -->

# SOTA-tmpf5nsz: When you may change the served model, train the draft heads jointly with the backbone: heads first, a lower learning rate for the backbone, its own loss kept, and on self-generated data a KL to the original model

## What to do

This applies only if you are allowed to serve a fine-tuned version of the
model rather than the model itself. If the model must stay as it is, train
the drafter alone ([SOTA-tmpdco7u](SOTA-tmpdco7u.md)'s frozen heads, or the drafters that
replaced them, [SOTA-229](SOTA-229.md)).

Medusa-2's recipe ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), §2.2.2 and Appendix B):

1. **Heads first.** Train the draft heads alone on the frozen backbone
   (Medusa-1), and initialise the joint run from them; or start jointly
   with the backbone term's weight ramped up from small over training. The
   authors found the two equally effective.
2. **Two learning rates.** Adapt the backbone through a LoRA (rank 32,
   α 16, on every linear layer including the LM head) at a quarter of the
   heads' learning rate: 5e-4 against 2e-3 for Vicuna-7B and 13B.
3. **Keep the backbone's loss.** Train on the backbone's language-model
   loss plus the heads' loss, with a weight λ0 between them (0.2 for
   Vicuna-7B and 13B, 0.01 for the one-stage runs).
4. **On self-generated data, distil the backbone to its original self.**
   Where the training data is the model's own replies to seed prompts,
   replace the backbone's next-token loss with KL(p_original ‖ p), the
   original obtained by switching the adapter off.

Then verify the heads' tree exactly with [SOTA-227](SOTA-227.md)'s rule, and evaluate the
fine-tuned model as a new model.

## Why

**Letting the backbone adapt makes the heads more accurate.** Heads on a
frozen backbone ([SOTA-tmpdco7u](SOTA-tmpdco7u.md)) reached 2.18× on Vicuna-7B and 2.33× on
Vicuna-13B at batch 1; trained jointly they reached 2.83× on both
([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Figure 3a). Across four chat models the joint version
accepted 3.01–3.51 tokens per step at 1.18–1.27× the cost of a plain step,
for 2.35–2.83× (Table 1). Table 3 puts the joint training at about 2.2× →
2.8× over the pruned-tree setting, values marked approximate.

**Each part answers a failure the authors saw.** Heads start with a large
loss whose gradient can distort the backbone, so they are warmed up first.
The backbone is already trained and the heads are not, so they get
different learning rates. Training the backbone on self-generated replies
with ground-truth tokens as labels lowered quality "even without training
Medusa heads", so the backbone is distilled toward its original
distribution instead (§2.3.2).

**Without the recipe, quality fell.** On Vicuna-7B, MT-Bench was 6.17 for
the original model, 5.925 after fine-tuning backbone and heads together
directly, 6.23 for Medusa-1 and 6.18 for Medusa-2 ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Table 2).
With the recipe the four models moved by +0.01, −0.07, −0.14 and +0.05
(Table 1).

## Conditions

**The served model changes.** This is not lossless against the model you
started with, whichever acceptance rule you verify with: the target being
verified is the fine-tune. Its quality was checked by one GPT-4-judged
MT-Bench average per model, with no repeats.

**The recipe is not ablated part by part.** Table 2 compares the whole
recipe with none of it, once. Which of warm-up, learning rates, backbone
loss and KL carries the quality is not known, and the KL's necessity rests
on one stated observation.

**Self-distilled models gained less speed.** The models trained on
self-generated data, Zephyr-7B and Vicuna-33B, reached 2.66× and 2.35×,
which the authors put down to the trade between preserving quality and
gaining speed (Figure 8).

**Batch 1, Hugging Face baseline, single runs.** Every speedup is against
the default Hugging Face implementation, at batch 1, with the GPU,
temperature and acceptance rule of the headline numbers unstated.

**No comparison with a drafter that leaves the model alone.** EAGLE-style
drafters, which read the sampled token and do not touch the target, ran
Medusa's released heads at 1.76–2.07× against their own 2.78–2.95× on the
same devices ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md), as recorded in [SOTA-tmpdco7u](SOTA-tmpdco7u.md)), but which
training level those heads were is not stated, and no paper runs Medusa-2
against such a drafter on one stack. Whether changing the model buys
anything over a better drafter is open.

**The same question arises for pretrained heads.** Multi-token-prediction
heads trained with the model ([SOTA-162](SOTA-162.md)) are the pretraining-time version
of heads and backbone trained together; nothing in the record compares the
two.

## Source

Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa, §2.2.2, §2.3.2, Tables 1–2 and
Appendix B. The reading is [NOTE-tmp0b84m](../notes.d/NOTE-tmp0b84m.md).

## Known implementations

- github.com/FasterDecoding/Medusa, the authors' release.
