---
number: 607
status: Active
formerly:
- SOTA-tmpzi71g
consensus: emerging
consensus_note: >-
  Three independent groups, three different cuts, one finding. LIT-887
  (Baichuan and ISCAS) removes a deep block with no repair and finds
  summarization and perplexity collapsing while MMLU holds. LIT-903
  (Meta FAIR and others) removes a deep block, heals it, and finds GSM8K and
  held-out loss degrading from the first layer while MMLU and BoolQ hold.
  LIT-892 (Emergence AI and Sakana AI) skips or rewires a central block
  of a frozen model and finds GSM8K failing first under every variant. Each
  is a within-model comparison on the same pruned checkpoint, and each is a
  single run. All three state the split themselves, ShortGPT only in its
  Limitations section and not in its abstract; none of the headline claims
  in the three abstracts reports it, which is the habit this practice is
  against.
title: 'Judge a depth-pruned model on held-out loss, generation and multi-step reasoning, not on knowledge multiple-choice benchmarks alone'
version: 1
tags:
- analysis-and-evaluation
- inference-optimization
date: '2026-12-10'
source:
# LIT-887 (ShortGPT) gives the split in tables rather than plots: MMLU
# flat while XSum and perplexity collapse on the same checkpoint.
# LIT-903 (Gromov et al.) shows it survives healing, at 70B, with
# GSM8K and held-out loss. LIT-892 (Transformer Layers as Painters)
# shows it under a different cut, a frozen central block, through GSM8K.
- LIT-887
- LIT-903
- LIT-892
introduced_by:
# ShortGPT's Limitations section is the first statement in the record that
# generative tasks fall "to nearly zero" while multiple-choice scores hold.
# It is stated as an observation; the instruction is the record's reading
# of it, which LIT-903's §5 makes explicitly.
- LIT-887
implementations: []
summary: >-
  Removing layers from a trained LLM damages it unevenly, and the benchmarks
  pruning papers lead with are the ones that hide it. In ShortGPT
  ([LIT-887](../literature.d/LIT-887.md)), Llama2-7B with 9 of 32 layers removed keeps MMLU (45.39 to
  43.96) while XSum goes from 19.40 to 0.67 and perplexity on a quantized
  copy from 8.03 to 40.78. In Gromov et al. ([LIT-903](../literature.d/LIT-903.md)), healed
  Llama-2-70B keeps MMLU to about 40% removed while GSM8K falls from about
  52% to about 10% by 20%. Three groups, three ways of cutting, single runs.
---
<!-- pattern-ok-file: retired-citations SOTA-563 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-607: Judge a depth-pruned model on held-out loss, generation and multi-step reasoning, not on knowledge multiple-choice benchmarks alone

## What to do

Whenever layers are removed, skipped or rewired in a trained model, by
[SOTA-563](SOTA-563.md)'s recipe or any other, evaluate the result on:

1. **Held-out loss or perplexity**, against the unpruned model on the same
   text.
2. **A generative task**, such as summarization, scored on the generated
   text.
3. **A multi-step reasoning task**, such as GSM8K, scored on the final
   answer after the model's own chain of thought.

Report each benchmark separately, as retention above chance, and drop
from any average the benchmarks the unpruned model was already at chance
on. Do not let MMLU, BoolQ or an average or median over a suite stand for
the pruned model's quality.

## Why

**On the same checkpoint, recall holds and generation does not.**
[LIT-887](../literature.d/LIT-887.md) removed nine layers from Llama2-7B and reported 13
benchmarks for the result (its Table 2). MMLU went from 45.39 to 43.96 and
BoolQ rose, 71.62 to 74.71. XSum, the one summarization task, went from
19.40 to 0.67, and Baichuan2-7B's from 20.82 to 0.04. The paper's
Limitations section says generative tasks fall "to nearly zero" at 25% of
layers removed on its 7B models. Its abstract does not mention it. The
same split appears in its Table 4, on a 4-bit Llama2-7B: with 23 of 32
layers left, PG19 perplexity is 40.78 against 8.03, and MMLU is 43.35
against 43.17.

**Healing does not close the gap.** [LIT-903](../literature.d/LIT-903.md) pruned and healed
Llama-2-70B and evaluated it beyond multiple-choice QA (§5, Figure 6).
GSM8K and HellaSwag "exhibit immediate degradation in performance with any
amount of pruning". Read off the plot, GSM8K pass@1 is about 52% unpruned,
about 30% at 10% of layers removed, about 10% at 20% and near zero past
30%, over a range where MMLU stays near 0.68. Its held-out C4 loss rises
from the first layer removed, healed or not (§4.2). That paper does not
state whether its §5 models were healed.

**A different cut fails the same way.** [LIT-892](../literature.d/LIT-892.md) skipped, reordered or
parallelized a central block of frozen Llama2-7B and summarized each
variant by a median of five chance-normalized benchmarks. With 3 layers
skipped the median is about 0.87 and GSM8K about 0.11 (its Figure 4, read
off the plot), and GSM8K falls fastest under every variant. The median
hides it.

**The split is not multiple-choice against generation.** HellaSwag and
PIQA are multiple-choice, and they fall too. In [LIT-887](../literature.d/LIT-887.md)'s Table 2,
HellaSwag goes from 71.26 to 53.02 and PIQA from 77.91 to 66.43, keeping
about 60% of their above-chance accuracy, where MMLU keeps 93% (the
record's arithmetic, [NOTE-489](../notes.d/NOTE-489.md)). In [LIT-903](../literature.d/LIT-903.md), CoT-MMLU, which makes
the model generate a chain of thought, stays flat as MMLU does. What holds
is recall of facts the benchmark asks about. That is why the instruction
names the benchmarks to distrust rather than the format.

**Averages make it worse.** [LIT-887](../literature.d/LIT-887.md)'s "about 90% of performance" is a
ratio of 13-benchmark averages that includes CMNLI and WSC, both at chance
in the dense model and so unable to fall. Leaving those two out gives
83.7% for Llama2-7B (the record's arithmetic, [NOTE-489](../notes.d/NOTE-489.md)), and the
average still carries XSum's collapse as a fraction of a point.

## Conditions

**Every result is a single run.** No paper here reports variance, and the
reasoning evidence after healing is one model (Llama-2-70B) and one
benchmark that is not multiple-choice. The size of the gaps, a
summarization score falling to zero and an arithmetic score falling by
four fifths while MMLU moves by under two points, is what makes single runs
enough to file this `Active`.

**Larger models degrade less, not differently.** At 13B, [LIT-887](../literature.d/LIT-887.md)'s
XSum goes from 23.45 to 17.59, and its Limitations section says the
decline was not as large there. The direction holds; the magnitude
shrinks.

**This says what to measure, not why.** [LIT-903](../literature.d/LIT-903.md) reads the split as
deep layers mattering for reasoning more than for knowledge (§5), and
[LIT-887](../literature.d/LIT-887.md) as errors accumulating over generated tokens (§5). Neither is
tested. [LIT-903](../literature.d/LIT-903.md)'s flat CoT-MMLU, which generates many tokens, cuts
against the second reading on one model.

**It is about removing depth from a trained model.** No paper here
measures a model trained shallow, or pruned in width, the same way, so the
practice is not evidence that those hide the same damage. It is a reason
to check.

## Source

Men, Xu, Zhang et al. (2024), [LIT-887](../literature.d/LIT-887.md), read as [NOTE-489](../notes.d/NOTE-489.md).
Gromov, Tirumala, Shapourian, Glorioso and Roberts (2024), [LIT-903](../literature.d/LIT-903.md),
read as [NOTE-491](../notes.d/NOTE-491.md). Sun, Pickett, Nain and Jones (2024), [LIT-892](../literature.d/LIT-892.md),
read as [NOTE-466](../notes.d/NOTE-466.md).

## Known implementations

-
