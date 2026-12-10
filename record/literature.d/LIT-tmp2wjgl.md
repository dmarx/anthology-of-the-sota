---
status: Active
title: 'ShortGPT: Layers in Large Language Models are More Redundant Than You Expect'
version: 1
tags:
- inference-optimization
- model-architecture
- analysis-and-evaluation
- numerics-and-precision
- model-stability
date: '2026-12-09'
published: '2024-03-06'
arxiv: '2403.03853'
first_author: 'Men'
keywords:
- 'layer-pruning'
- 'layer-removal'
- 'block-influence'
- 'structured-pruning'
- 'depth-pruning'
- 'pre-norm'
- 'layer-redundancy'
- 'model-compression'
- 'post-training-quantization'
implementations: []
extends:
- LIT-114
summary: >-
  Men, Xu, Zhang et al. (2024), [ARXIV-2403.03853](https://arxiv.org/abs/2403.03853). Score each layer of a
  trained model by one minus the cosine similarity of its input and output
  on a calibration set (Block Influence), then delete the lowest-scoring
  layers with no fine-tuning. On Llama2-7B, removing 9 of 32 layers (27.1%
  of parameters) leaves a 13-benchmark average of 41.24 against 47.78 dense,
  above LaCo (38.41), LLM-Pruner and SliceGPT. All three baselines are
  copied from LaCo's paper, and LLM-Pruner runs without its repair step.
  Single runs, shots unstated. Generation collapses: XSum goes from 19.40
  to 0.67. The one timing is 1.19× throughput for 9 layers removed
  from a GPTQ model; "~25% less computation" is a parameter count.
---
<!-- inactive-ok-file: SOTA-190, SOTA-tmp9sqkn, SOTA-tmpjhp18, THEORY-096 — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmp2wjgl: ShortGPT: Layers in Large Language Models are More Redundant Than You Expect

Men, Xu, Zhang, Wang, Lin, Lu, Han and Chen (2024), [ARXIV-2403.03853](https://arxiv.org/abs/2403.03853),
submitted 6 March 2024; read at v3 (11 October 2024). Baichuan Inc. and
ISCAS. No code is linked in the paper.

## Key takeaways

- **The method** (§3). Block Influence for layer *i* is one minus the
  mean cosine similarity between its input and output hidden states,
  over the tokens of a calibration set (PG19). Rank once on the unpruned
  model, delete the *n* lowest-scoring layers, done. No iteration, no
  re-scoring after each removal, and no fine-tuning in the main results.
  The calibration set size for scoring is not stated
- **Which layers go** (Appendix D, Table 9). On every model it is a
  nearly contiguous block deep in the network, short of the last two to
  four layers: 21–29 of Llama2-7B's 32, 26–35 of Llama2-13B's 40, 22–30
  of Baichuan2-7B's 32, 26–35 of Baichuan2-13B's 40. The first layers
  and the last are kept. Per-layer BI is high at layer 0 (about 0.5),
  falls with depth to about 0.04 near layer 27, and jumps to about 0.3
  at the last layer (Figure 4, read off the plot)
- **The last layer's importance is its FFN** (Table 1, 100 PG19
  samples, Llama2-7B). Perplexity 7.60 intact, 13.37 without the last
  layer, 7.65 without only its attention, 12.35 without only its FFN.
  The paper reads the last FFN as part of the classifier
- **Main comparison** (Table 2): Llama2-7B and 13B, Baichuan2-7B and 13B,
  13 benchmarks, about a quarter of parameters removed. Average against
  dense: Llama2-7B 41.24 against 47.78, Llama2-13B 50.53 against 55.14,
  Baichuan2-7B 49.08 against 57.67, Baichuan2-13B 54.43 against 62.31.
  LaCo, the nearest baseline, scores 38.41, 47.62, 42.93 and 53.43.
  The baseline rows are taken from LaCo's paper, not re-run. LLM-Pruner
  is run "for fair comparison" without the post-training it was designed
  with
- **"About 90% of performance"** is a ratio of averages (86.31, 91.64,
  85.10, 87.35) over a set that includes CMNLI (dense 32.99, three-way)
  and WSC (dense 50.00, two-way), both at chance in the dense model and
  so unable to fall. Leaving those two out, the record's arithmetic gives
  83.7% for Llama2-7B
- **Generation collapses** (Table 2, §5). XSum, the one summarization
  task, goes from 19.40 to 0.67 on Llama2-7B and from 20.82 to 0.04 on
  Baichuan2-7B, and to 17.59 and 15.14 at 13B. The Limitations section
  says generative tasks fall "to nearly zero" at 25% removal on the 7B
  models. The abstract and conclusion do not mention it. Perplexity tells
  the same story as XSum: on the GPTQ model, 9 of 32 layers removed takes
  PG19 perplexity from 8.03 to 40.78 while MMLU reads 43.35 against 43.17
  (Table 4)
- **Same-protocol comparisons** (Appendix C, Tables 7 and 8). Against
  LLM-Pruner's own table on Llama-1 7B and 13B: 58.12 against 56.82 at
  21.9% and 20%, and 61.98 against 61.79. It is not said whether these are
  LLM-Pruner's tuned or untuned rows. Against SliceGPT's own table on
  Llama-2 7B, 13B and 70B, five zero-shot tasks: ShortGPT loses at 7B, 20%
  (60.93 at 21.9% against 63.45) and at 70B, 20% (71.68 against 72.34),
  ties at 70B, 25%, and wins elsewhere. Table 8 has transcription errors:
  SliceGPT's 13B 20% row repeats its 7B 20% row in four of five cells and
  the average, the three 70B ShortGPT rows give PIQA and ARC-e the same
  value, and the 70B 20% cells average 71.11, not the 71.68 printed
- **Metric comparison** (§4.3, Figure 5). Removing layers in BI order
  gives the lowest perplexity at every pruning ratio on Llama2-7B and 13B
  against removing from the front, from the back, or by Relative
  Magnitude. On MMLU, removing from the back matches BI on 7B and holds up
  better than BI on 13B past about 40%. The paper says so in one sentence.
  MMLU falls off a cliff at about 30% on 7B rather than declining smoothly
- **Speed is timed once** (Table 4). On a GPTQ 4-bit Llama2-7B, 1.02× to
  1.19× tokens per second for 1 to 9 of 32 layers removed. 9 layers is
  28% of depth and buys 16% less time per token. Batch size, sequence
  length and hardware for that measurement are not given (8×A100 is the
  only hardware the paper names). Memory is not measured. The conclusion's
  "reducing … computational requirements by approximately 25%" is the
  parameter share
- **"Orthogonal to quantization"** (Table 5) means the two can be
  applied together, not that their costs are independent. On Llama2-7B
  MMLU, 4-bit GPTQ costs 0.5 and layer removal 1.4, but both together cost
  3.0 or 4.2 depending on order
- **Repair** (§4.6, Table 6, Appendix F). Replacing the removed layers
  with a lightweight gated MLP (hidden size 2048) and training for 50B
  tokens at peak learning rate 2e-5 lifts Llama2-7B's average from 41.22 to
  43.16, against 47.78 dense. XSum recovers from 0.67 to 4.89. The
  training data are not named. Nothing compares repaired ShortGPT
  against repaired baselines, or against training without the MLP
- **Non-transformers** (Table 3). Mamba-2.8B keeps 90.42% of its average
  at 25% removed, RWKV-v5-7B 73.16%. Mamba's dense MMLU is 26.29 and
  CMMLU 25.32, both at chance
- **The pre-norm argument** (§2.1, Appendix A, Figure 2). From Xiong et
  al.'s bound on the hidden-state norm at initialization, the paper
  derives that a pre-norm layer's input and output have cosine similarity
  Θ(√(L/(L+1))) − O(1/√(L+1)), approaching 1 with depth. In a 32-layer,
  d = 2048 model trained by the authors, pre-norm layers 3 to 31 sit near
  0.95 similarity after a few billion tokens, against 0.4–0.8 for
  post-norm. The post-norm run diverged at about 26B tokens, so that
  comparison is between a run that trained and one that did not

## Standing in the anthology

**Filed as the first layer-pruning method in the record that is compared
against other pruning methods and timed.** [THEORY-020](../theory.d/THEORY-020.md) declines to recommend pruning
because no paper in its line compared against a pruning method or
measured anything a deployment decides on. This one does both, thinly.
The baselines are another paper's numbers, LLM-Pruner runs without its
repair, the timing is one configuration of a quantized model with its
batch and sequence length unreported, and every number is one run.
Read in full: [NOTE-tmpniwa2](../notes.d/NOTE-tmpniwa2.md).

It extends Xiong et al. ([LIT-114](LIT-114.md)) the way the record's other
pre-norm papers do, by taking a result proved at initialization and
deriving a consequence for depth. Xiong et al.'s Lemma 1 bounds the
expected squared norm of a Pre-LN hidden state between (1 + L/2)d and
(1 + 3L/2)d. Appendix A takes that bound, assumes each sublayer adds an
O(1) update, and concludes that a deep layer's output is nearly parallel
to its input. That is the same mechanism [THEORY-096](../theory.d/THEORY-096.md) holds from [LIT-639](LIT-639.md),
derived by a different route. The paper says itself (§2.2) that the
argument predicts the last layer should be the most redundant, and it is
one of the least.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Superior performance over previous
state-of-the-art pruning methods" rests on a table whose baselines are
copied, and on a fair-protocol table where SliceGPT is ahead at 7B and at
70B, 20%. "Maintains approximately 90% performance" counts two benchmarks
the dense model was already at chance on, and averages away a
summarization score that falls to zero. The introduction's headline
example, Llama2-13B MMLU "from 55.0 to 52.2", does not match Table 2,
which gives 54.69. "Orthogonal to quantization" is compatibility: the
combined MMLU cost is more than the sum of the two. The sentence that
decides whether to use it is in the Limitations: generation fails at 25%
on 7B models.

**What it does not move.** Nothing here trains a model; every result is
a cut made to a finished checkpoint. So it says nothing about whether
those layers were worth training, and nothing about [SOTA-190](../practices.d/SOTA-190.md)'s advice
to scale depth first. Figure 2's pre-norm against post-norm similarity
does not bear on [SOTA-032](../practices.d/SOTA-032.md). Its post-norm run diverged, and the paper
reads the higher pre-norm similarity as a source of redundancy, not as a
reason to change the placement.

Its deep-block selection, last-layer result and single timing are evidence for [SOTA-tmpjhp18](../practices.d/SOTA-tmpjhp18.md); its Table 2 XSum and Table 4 perplexity against flat MMLU are the primary evidence for [SOTA-tmpzi71g](../practices.d/SOTA-tmpzi71g.md), which takes its Limitations sentence as the first statement.

Its Table 4 timing, 1.19x tokens/s where the layer share predicts 1.39x, is the primary evidence for [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md), the record's rule to report a speedup as measured time rather than a proxy.
