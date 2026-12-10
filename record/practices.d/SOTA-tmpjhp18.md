---
status: Proposed
promote_when: >-
  A depth-pruned and healed model compared at the same parameter count
  against at least one other way of reaching that size, run by the same
  group under the same protocol: a width-pruned model repaired with the same
  budget, or a model distilled or trained to that size. With decoding
  latency and memory measured at a stated batch size and sequence length,
  held-out loss and a generative task reported beside multiple-choice
  accuracy, and more than one run per arm. What would not satisfy it:
  another selection rule shown to keep MMLU flat for longer, or a table
  that beats LLM-Pruner or SliceGPT on numbers copied from another paper
  without their repair. That is a claim about how to cut, which two groups
  already agree on, and not about whether cutting is the way to get a
  smaller model.
consensus: emerging
consensus_note: >-
  Two independent groups, working concurrently (LIT-tmp2wjgl from Baichuan
  and ISCAS, LIT-tmpd6yvy from Meta FAIR, UMD, Cisco, Zyphra and MIT),
  converge on where to cut: a nearly contiguous block deep in the network,
  short of the last layers, found by how little it turns the hidden state.
  A third (LIT-tmp5deos), skipping a central block of a frozen model, finds
  the first and last layers fragile and the loss steep. None of the three
  compares against a smaller model trained or distilled to the pruned size,
  and only one times the result, once. So the field agrees on how to cut and
  has not measured whether to. Not `contested`: no group in the record
  argues against depth pruning. THEORY-020's refusal is this record's
  judgement, not a published disagreement.
title: 'To cut depth from a trained LLM used for short-answer tasks, remove one contiguous block from the deep half, keep the first and last layers, and heal with a short low-rank fine-tune'
version: 1
tags:
- inference-optimization
- model-architecture
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmpd6yvy (Gromov et al.) holds the whole instruction: the contiguous
# block chosen by angular distance, QLoRA healing, seven models from 2.7B to
# 70B, the comparison against random and shallow blocks, and the finding
# that after healing the block just before the last layer does as well.
# LIT-tmp2wjgl (ShortGPT) is the independent, unhealed version: the same
# deep block found by a per-layer score on four 7B–13B models, the only
# comparison against other pruning methods, the only timing, and the
# evidence that the last layer must stay.
- LIT-tmpd6yvy
- LIT-tmp2wjgl
introduced_by:
# The contiguous block plus a low-rank heal is Gromov et al.'s (26 March
# 2024). ShortGPT published the similarity-scored deep cut twenty days
# earlier with no heal, and layer removal itself is older (LaCo and others,
# not in the record).
- LIT-tmpd6yvy
implementations: []
summary: >-
  Gromov et al. (2024), [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md): drop the contiguous block of layers
  whose input and output are closest in angular distance, then heal with
  QLoRA on 164M–328M tokens of C4. On seven base models from 2.7B to 70B,
  MMLU and BoolQ hold until 20–55% of layers are gone, depending on family,
  then fall to chance. ShortGPT ([LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md)), unhealed, removes the same
  deep block from Llama2 and Baichuan2 at 7B and 13B. What holds is
  short-answer recall: held-out loss, generation and arithmetic degrade from
  the first layer removed ([SOTA-tmpzi71g](SOTA-tmpzi71g.md)). Single runs, and nothing compares
  the result with a smaller model trained or distilled to that size.
---
<!-- inactive-ok-file: SOTA-190, SOTA-322, SOTA-403, SOTA-411, SOTA-tmp5a1p6, SOTA-tmpfb42i — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpjhp18: To cut depth from a trained LLM used for short-answer tasks, remove one contiguous block from the deep half, keep the first and last layers, and heal with a short low-rank fine-tune

## What to do

When a finished decoder must lose depth, and what it will be used for is
short-answer recall (multiple-choice or one-word questions over knowledge
it already has):

1. **Choose n, the number of layers to remove**, and expect a ceiling that
   depends on the model family, not only its depth. Measure it on yours.
2. **Find the block.** Run the unpruned model over a calibration set. For
   each starting layer ℓ, take the angular distance between the final
   token's hidden state entering layer ℓ and entering layer ℓ + n, averaged
   over samples. Remove the n consecutive layers starting at the ℓ that
   minimizes it, wiring the input of ℓ straight to the old ℓ + n
   ([LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md), §3.2). It will land in the deep half.
3. **Keep the first few layers and the last one.** Do not let a rule
   that removes layers from the end take the final layer.
4. **Heal.** Fine-tune the pruned model briefly with low-rank adapters on
   general text: [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md) uses QLoRA with adapters on the feed-forward
   modules, 5,000 steps at batch 16 on C4. If you heal, the simplest choice
   of block, the n layers just before the final layer, does about as well
   as the measured one.
5. **Then evaluate it as [SOTA-tmpzi71g](SOTA-tmpzi71g.md) says**, on held-out loss and on a
   generative multi-step task. The gains this practice promises are on
   recall, and the losses it hides are elsewhere.

## Why

**A deep block can go while recall holds.** [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md) removed the
most-similar contiguous block from seven base models (Llama-2 7B, 13B and
70B, Qwen 7B and 14B, Mistral-7B, Phi-2) and healed each. MMLU and BoolQ
stay near the unpruned model and then drop to chance "at a pruning fraction
around 45%-55% for models in the Llama-2 family, 35% for Mistral 7B, 25% for
Phi-2, and 20% for models from the Qwen family" (§4.1). Read off its Figure
2, healed Llama-2-70B holds about 0.68 MMLU against 0.69 unpruned out to
about 40% of its 80 layers removed.

**Where to cut is agreed by two groups that did not compare notes.**
[LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md)'s distances are smallest among the deeper layers in all seven
models, and every block that includes the final layer is at or near the
maximum (its Figure 4). [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) scored each layer of Llama2 and
Baichuan2 by one minus the cosine of its input and output, removed the
lowest-scoring quarter with no repair, and the layers it chose were nearly
contiguous and deep: 21–29 of Llama2-7B's 32, 26–35 of Llama2-13B's 40
(its Table 9). Removing those nine layers from Llama2-7B took MMLU from
45.39 to 43.96 (Table 2). Both papers find the ends fragile.
[LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md)'s perplexity on PG19 goes from 7.60 to 13.37 when only the
last layer is removed, and most of that is the last layer's feed-forward
block (12.35 without it; Table 1). Removing from the front sends MMLU to
chance within the first few layers (Figure 5, read off the plot).
[LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md)'s shallow-block arm reaches chance by about 5% removed and a
random choice of layers by about 25%, where the similarity-chosen block
holds to about 40% (Appendix C.4, one Llama-2-7B, one run, read off the
plot).

**The heal repairs the seam.** Unhealed, [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md)'s held-out C4 loss
reaches the level of uniform guessing at about the fraction where QA
collapses. Healed, it rises "slowly and linearly" instead (§4.2): for
Llama-2-70B about 1.8 nats unpruned and about 2.4 at 40% removed, read off
Figure 5, against about 10 unhealed. BoolQ has no flat region at all
without the heal. On Llama-2-70B the simple block just before the last
layer, which collapses quickly unhealed, is "quite comparable" to the
similarity-chosen one after healing, with similarity "marginally" better on
loss at every fraction (§4.4). So the measurement matters most when you
will not heal. The heal is cheap. It runs on one 40GB A100.

**Against other pruning methods it is about even, and thinly measured.**
[LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) is the only paper here that compares against width pruning.
Its headline table beats LaCo, SliceGPT and LLM-Pruner at about 25% of
parameters (Llama2-7B average 41.24 against 38.41 for LaCo, dense 47.78),
but the baseline rows are copied from LaCo's paper and LLM-Pruner runs
without the repair it was designed with. On SliceGPT's own protocol it
loses at 7B and at 70B, 20%, and wins at 13B and at higher ratios (its
Table 8, which has transcription errors).

## Conditions

**Only for short-answer use.** In both papers what survives is knowledge
recall. [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md)'s GSM8K on Llama-2-70B falls from about 52% to about
10% by 20% removed (Figure 6, read off the plot), and [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md)'s XSum
on Llama2-7B goes from 19.40 to 0.67 at the ratio where MMLU barely moves
(Table 2). [SOTA-tmpzi71g](SOTA-tmpzi71g.md) holds that evidence. A model that will generate,
summarize or do arithmetic is not served by this practice, and the record
holds no repair that restores it: [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md)'s heaviest heal, a
replacement MLP trained on 50B tokens, brings XSum from 0.67 to 4.89 of
19.40 (Table 6, one run, data unnamed). It has no arm that retrains
without the MLP or heals the same cut with adapters, so what the
replacement MLP itself contributes is unmeasured, and the record files no
practice for it.

**The saving is barely measured.** [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md) times nothing. The one
timing is [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md)'s: 23 of 32 layers left in a 4-bit GPTQ Llama2-7B
gives 5147 against 4331 tokens per second, 1.19×, for 28% of layers removed
(Table 4), with batch size, sequence length and hardware unreported. Memory
is never measured. Expect the speedup to be smaller than the share of
layers removed. If you also quantize, evaluate the combined model rather than adding the
two costs: in [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md)'s Table 5, 4-bit GPTQ cost Llama2-7B 0.5 MMLU points
and the layer removal 1.4, and the two together 3.0 (quantize, then remove)
or 4.2 (remove, then quantize), while in its Table 4, on a different 4-bit
checkpoint, the same removal left MMLU at 43.35 against 43.17. That table
moves by about 1.5 points between adjacent layer counts, so the
interaction is one model, one benchmark and within the noise of single
runs: a reason to measure, not a law.

**No comparison with the alternative that matters.** Nobody here compares
a pruned and healed model with a model trained or distilled to the same
size. Without that, the practice says how to cut and not whether cutting
beats the alternatives. That is what `promote_when` asks for.

**The ceiling is the family's.** At 32 layers the collapse fraction runs
from 20% (Qwen-7B) to about 50% (Llama-2-7B), so depth does not set it.
[LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md) suggests "islands" of high similarity among Qwen's shallow
layers as the reason (§4.3) and does not test it. The Llama-2 models at 32,
40 and 80 layers collapse at about the same fraction.

**Heal at low rank, on general text, and do not trust a heal judged on
MMLU alone.** [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md) healed at rank 64 except where that harmed the
model compared with no healing, and then chose rank 2, 4 or 8 by MMLU, the
reported benchmark (Appendix C.3). Its healed Llama-2-7B sits below the
unhealed one on MMLU over much of the range (Figure 2, read off the plot).
Every point is one healing run at seed 0; three seeds on Llama-2-13B
showed "no meaningful effect" (Figure 9). Whether evaluation used the 4-bit
base is not stated.

**Base models only.** Every model in both papers is a pretrained base,
none instruction-tuned. No paper here shows what pruning does to a model's
post-training.

**A frozen central cut is a different, worse intervention.** [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md)
skipped a central block of frozen Llama2-7B with no heal and lost about 40%
of a chance-normalized median score at 5 of 32 layers. That differs from
this practice in both the block and the heal, and it is why the location
and the heal are part of the instruction, not details of it. For a frozen model that
may not be retrained, running the central block in parallel and looping
it degrades more slowly than skipping it, and is filed as [SOTA-tmp5a1p6](SOTA-tmp5a1p6.md) at
`Deferred`; nobody has compared it with the deep-block deletion here.

**It says nothing about training.** A finished model surviving the loss of
deep layers does not show they were wasted in training. [SOTA-190](SOTA-190.md), [SOTA-322](SOTA-322.md),
[SOTA-403](SOTA-403.md) and [SOTA-411](SOTA-411.md) are about how to spend parameters before or during
training and are not moved.

**Removable is not unused.** [SOTA-tmpfb42i](SOTA-tmpfb42i.md) holds the evidence, at head and
MLP level in GPT-2 small, that a component can carry a behaviour and still
cost little to remove because others take over; cutting a block under this
practice says the model survives without it, not that the block did
nothing.

## Source

Gromov, Tirumala, Shapourian, Glorioso and Roberts (2024), [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md),
read as [NOTE-tmpo8jjs](../notes.d/NOTE-tmpo8jjs.md). Men, Xu, Zhang et al. (2024), [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md), read as
[NOTE-tmpniwa2](../notes.d/NOTE-tmpniwa2.md).

## Known implementations

-
