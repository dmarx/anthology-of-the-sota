---
status: Active
title: 'Transformer Layers as Painters'
version: 1
tags:
- model-architecture
- analysis-and-evaluation
- inference-optimization
- representation-learning
date: '2026-12-09'
published: '2024-07-12'
arxiv: '2407.09298'
first_author: 'Sun'
keywords:
- 'layer-skipping'
- 'layer-reordering'
- 'parallel-layers'
- 'looped-layers'
- 'frozen-model-ablation'
- 'cross-layer-representation-similarity'
- 'depth-pruning'
implementations:
- github.com/floatingbigcat/transformer_layers_as_painters
extends:
- LIT-417
summary: >-
  Sun, Pickett et al. (AAAI 2025), [ARXIV-2407.09298](https://arxiv.org/abs/2407.09298). Six inference-time
  rewirings of the middle layers of frozen pretrained models (skip, replace
  with the centre layer, reverse, shuffle, run in parallel and average, loop
  the parallel average): Llama2-7B in full, 13B and 70B for skipping only,
  BERT-Large on GLUE, Mistral-7B and Pythia-6.9B in an appendix. The first
  and last few layers are fragile and the middle is not. Every result is a
  plot, one run per point (shuffling averaged over 10 seeds), no error bars.
  Read off the Llama2-7B plots, skipping 5 of 32 layers keeps about 0.6 of
  the normalized median score and looped-parallel about 0.9. Replacing
  middle layers with the centre layer is near random by 5. GSM8K collapses
  under every variant. The "trade accuracy for latency" in the abstract is
  computed, not timed, and its one worked example sits near zero on the
  paper's own plot.
---
<!-- inactive-ok-file: SOTA-125, SOTA-190, SOTA-tmp5a1p6 — Deferred/Proposed; cited as related work, its status noted where it bears -->

<!-- inactive-ok-file: THEORY-023, SOTA-411, SOTA-403 — Proposed; named as documents this paper sits beside, not relied on -->

# LIT-tmp5deos: Transformer Layers as Painters

Sun, Pickett, Nain and Jones (2024), [ARXIV-2407.09298](https://arxiv.org/abs/2407.09298), submitted 12 July
2024; v4 (12 February 2025) is the AAAI 2025 version. Emergence AI and
Sakana AI. Code released.

## Key takeaways

- **No training, except where said** (§1, §2). Standard pretrained
  checkpoints, never fine-tuned, with two exceptions the paper names:
  GLUE's protocol fine-tunes BERT-Large on each task *after* the
  intervention, so the main BERT results are not frozen (Appendix A.9
  repeats them with only a trained head), and Appendix A.2 fully
  fine-tunes skipped Llama2-7B models on ARC
- **Models and benchmarks** (§2). Llama2-7B (32 layers) carries every
  experiment. Llama2-13B and 70B appear only in the single-layer
  LAMBADA sweep (Figure 2), the similarity maps (Figure 3) and the
  multi-layer skip (Figure 12). BERT-Large (24 layers) is evaluated on
  seven GLUE tasks, QQP and MNLI left out for cost. Mistral-7B and
  Pythia-6.9B get one summary plot each (Appendix A.5). Llama scores are
  ARC, HellaSwag, GSM8K, WinoGrande and LAMBADA, each normalized so that
  0 is random guessing and 1 the unmodified model, then summarized by
  the **median of the five**. Shot counts, harness and sample sizes are
  not given
- **Six interventions on a central block of layers** (Figure 1, §3.2 to
  §3.7). Skip it. Replace every layer in it with the centre layer
  ("Middle Repeat"). Run it reversed. Run it in random order (10 seeds).
  Run its layers in parallel on the same input and average the outputs.
  Feed that average back through the parallel block three times
  ("Looped Parallel 3X")
- **Outer layers are fragile, middle layers are not** (Figure 2).
  Skipping layer 0 or 1 of Llama2-7B takes LAMBADA accuracy from about
  0.74 to about 0; skipping any one middle layer leaves it near 0.7;
  swapping the last two layers drops it to about 0.5. The same shape holds
  at 13B and 70B, with an isolated dip at 70B near layer 6 (values read
  off the plot)
- **Three similarity classes** (Figure 3, Appendix A.3). Mean cosine
  similarity of hidden states puts layers in beginning, middle and ending
  groups. In Pythia, from 70M to 12B, the ending group stays one layer
  and the beginning and middle groups grow with depth. That is the
  paper's reading of heatmaps, and it says itself that high similarity
  only suggests a shared space
- **Skipping degrades fast, not gracefully** (Figure 4, read off the
  plot). Llama2-7B's normalized median is about 0.87 with 3 layers
  skipped, 0.61 with 5 and 0.27 with 7. GSM8K is near 0.1 by 3
- **Order matters less than presence** (Figures 6, 7, 11). Reversed and
  shuffled blocks beat skipping the same block. Shuffled holds about
  0.87 at 5 layers and 0.83 at 7, against 0.61 and 0.27 for skipping
- **Weight sharing at inference is the worst variant** (Figure 5, §3.3).
  Replacing the middle layers with copies of the centre layer gives about
  0.60 at 3 layers and 0.10 at 5. Appendix A.4 shows the repeated layer
  pushes hidden states out of the shared region of the similarity map
- **Parallel and looped parallel** (Figures 8, 9, 10). Parallel holds
  about 0.94 at 3 layers and 0.82 at 5, but GSM8K is about 0.18 at 3.
  Looping the parallel average three times gives about 0.98 at 3, 0.91 at
  5 and 0.82 at 7, and is the best variant on Llama2-7B and BERT, close
  to random order. With 1 layer affected it scores about 0.82, below the
  untouched model. Over 1 to 28 iterations (Figure 10) the best count
  grows roughly linearly with the number of parallelized layers
- **Reasoning breaks first** (§3.6, A.7). GSM8K and ARC fall fastest under
  every variant. One GSM8K transcript from the parallel model sets up the
  sum correctly and gets the arithmetic wrong. That is one example, and
  the "order-dependent reasoning" reading is an interpretation of it
- **Scale** (Figure 12, A.1). Plotted against the *percentage* of layers
  skipped, the Llama2 7B, 13B and 70B curves nearly coincide: about 0.4
  at 20% and about 0.1 at 40%. The fraction a model tolerates does not
  grow with size across that range
- **Fine-tuning after skipping** (Figure 13, A.2): one epoch on ARC's
  training set, lr 5e-5, batch 64. It scores above the frozen skipped
  model below about 30% skipped and below it above that. The reference
  line is the *un-fine-tuned* full model, so the 1.4 at one skipped layer
  is a fine-tuning gain, not a skipping gain
- **Repeating layers in place** (Figure 17, A.6, two sentences of text).
  Repeating middle layers of Llama2-7B two or three times stays below the
  full model: about 0.93 to 0.97 median at 2× across 1 to 27 layers, and
  0.80 to 0.87 at 3×. The exact procedure is not described
- **Other models** (A.5). Mistral-7B follows Llama2-7B, though from the
  plot random order rather than looped parallel is its best variant.
  Pythia-6.9B is "less robust", especially to reordering, and every
  variant is near random by about 10 layers

## Standing in the anthology

**Filed as the second measurement of the localized-sensitivity result,
from a different group, and the first in the record at 70B.** It extends
[LIT-417](LIT-417.md): Lad et al. deleted or swapped one layer at a time in GPT-2 and
Pythia, and this paper repeats that sweep on Llama2 up to 70B, then
applies block-wise interventions Lad et al. did not run. The paper calls
its set "a super set of such ablations for the frozen transformer models"
(§4). The two agree on the part [THEORY-020](../theory.d/THEORY-020.md) holds: the first and last
layers are fragile, the middle is not, and moving a layer costs less than
removing it. They differ on scale. Lad et al. report robustness growing
with depth. Here, as a fraction of depth, it does not (Figure 12). Read
in full: [NOTE-tmp5n74f](../notes.d/NOTE-tmp5n74f.md).

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Graceful" covers a loss of about
40% of the normalized median after skipping 5 of 32 layers. The latency
claim is never measured. §5's one example says the parallel variant at
N = 8 "should be about half" the latency of Llama2-7B, which is 17
layers in parallel, and Figure 8 puts that configuration at about 0.05
of the full model. The robustness to parallel execution excludes math in
the body ("Yes, except for our math-heavy benchmarks") and not in the
abstract. The median of five benchmarks hides GSM8K, which fails first
under every variant.

**What it does not move.** Every intervention is applied to a model
trained without it, so nothing here prices a technique applied in
training. Middle Repeat swaps trained weights for another layer's at
inference. That says nothing about [SOTA-403](../practices.d/SOTA-403.md), which concerns weights
shared from initialization. The repeated-layer result (A.6) is the
frozen-model counterpart of a sentence [SOTA-411](../practices.d/SOTA-411.md) already holds, that a
model trained at one depth does not gain from extra iterations. [SOTA-190](../practices.d/SOTA-190.md)
and [SOTA-125](../practices.d/SOTA-125.md) are about how to spend parameters before training, and a
frozen model's tolerance for losing a few layers says nothing about
whether those layers were worth training.

Its GSM8K failing first under every rewiring, while the five-benchmark median holds, is evidence for [SOTA-tmpzi71g](../practices.d/SOTA-tmpzi71g.md) that the split is not specific to a similarity-chosen deep cut.

Its parallel and looped-parallel variants are the only evidence for [SOTA-tmp5a1p6](../practices.d/SOTA-tmp5a1p6.md), filed `Deferred` because, matched on sequential depth rather than on layers affected, the advantage over skipping is small except when looping, and nothing is timed; its Middle Repeat result is recorded in [SOTA-403](../practices.d/SOTA-403.md) as the reason sharing must be trained in.
