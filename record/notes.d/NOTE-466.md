---
number: 466
status: Read
formerly:
- NOTE-tmp5n74f
paper: 'LIT-892'
title: 'Transformer Layers as Painters'
version: 1
date: '2026-12-09'
summary: >-
  Inference-time rewiring of the middle layers of frozen Llama2-7B (13B and
  70B for skipping only), BERT-Large, Mistral-7B and Pythia-6.9B. The first
  and last few layers are fragile; in the middle, order matters less than
  presence, and replacing layers with copies of one layer is worst. Every
  number is read off a plot. One run per point, a five-benchmark median, no
  latency measured. Skipping 5 of 32 layers keeps about 0.6 of the
  normalized median, and GSM8K fails first under every variant. Read in
  full at arXiv v4, appendix included.
---

<!-- pattern-ok-file: retired-citations THEORY-023, SOTA-411, SOTA-403, SOTA-190, SOTA-125 — Proposed; each is named to say what this paper does or does not bear on, not relied on -->

# NOTE-466: Transformer Layers as Painters

Read in full from the arXiv v4 PDF (12 February 2025, the AAAI 2025
version): five sections, references and Appendix A.1 to A.9. The text
contains **no numerical results at all**. Every figure in this note was
read by eye off the rendered plots, at about ±0.03 on a 0 to 1 axis, and
should be quoted as approximate. Three figure references in v4's text are
broken ("Figure ??"): the one in §3.1 is Figure 2, the one in §3.7 is
Figure 10. Earlier arXiv versions were not compared.

## Contribution

A catalogue of what happens when the middle layers of a frozen pretrained
transformer are rewired at inference: skipped, replaced with copies of the
centre layer, reversed, shuffled, run in parallel and averaged, or run in
parallel and looped. Before it, the record had single-layer deletion and
adjacent swaps on GPT-2 and Pythia ([LIT-417](../literature.d/LIT-417.md)). This adds block-wise
interventions, Llama2 up to 70B, an encoder (BERT-Large) and a ranking of
the interventions against each other.

## Key insight

**In the middle of a trained stack, a layer's presence matters more than
its position, and a layer's own weights matter more than either.** Moving
or parallelizing middle layers costs less than removing them, and putting
one layer's weights in all their places costs most. The paper's reading
is that the middle layers share a representation space and do different
things in it. The painter analogy is offered as "a tool for thinking"
and explicitly not as a theory (§1).

## Assumptions

- Standard pretrained checkpoints, frozen. Exceptions: BERT on GLUE is
  fine-tuned per task after the intervention (the standard protocol,
  §2), A.9 repeats BERT with only a trained head, and A.2 fine-tunes
  skipped Llama2-7B on ARC
- Llama2-7B (32 layers, 202M parameters per layer) for every
  intervention. 13B (40) and 70B (80) only for single-layer LAMBADA
  (Figure 2), similarity maps (Figure 3) and multi-layer skip
  (Figure 12). BERT-Large: 24 layers, 340M
- Llama benchmarks: ARC (challenge, per A.2), HellaSwag, GSM8K,
  WinoGrande, LAMBADA. Each is normalized with 0 for random or
  majority-class guessing and 1 for the full model, and the headline is
  the median of the five. Shot count, prompt format, harness and number
  of examples are not stated
- BERT: seven GLUE tasks (CoLA, MRPC, QNLI, RTE, SST-2, STS-B, WNLI),
  unnormalized average. QQP and MNLI left out "because of the high
  computational cost" (A.8)
- The block is centred: for start layer N, the first N and last N
  layers run normally. "Number of affected layers" is the size of the
  middle block
- One run per point. Random order averages 10 seeds. No error bars,
  confidence intervals or significance tests anywhere
- Similarity maps use the mean cosine similarity of hidden states, over
  the benchmarks for Llama and BERT and over 100 LAMBADA samples for
  Pythia (A.3)

## Key results

All Llama2-7B values are the normalized median, read off the plots.

- **Single layers** (Figure 2, LAMBADA accuracy): full model about 0.74
  at 7B. Skipping layer 0 or 1 gives about 0. Skipping or swapping any
  middle layer stays between about 0.67 and 0.74. Swapping the last two
  gives about 0.49. At 13B, skipping early layers 0 to 3 dips to between
  0 and 0.5. At 70B, only layer 0 and one layer near 6 (about 0.47) dip
  badly
- **Similarity classes** (Figure 3, A.3, Figure 14): beginning, middle
  and ending blocks. In Llama2-13B, the text reads layer 0, layers 1 to 3,
  the middle, and the last one or two. In Pythia (14M to 12B), the
  ending block is one layer at every size; even 70M shows the three
  blocks. A.3's headline says the beginning layers grow in proportion to
  depth, and the sentence before it says their proportion decreases
- **Skip** (Figure 4): about 0.95 at 1 layer, 0.87 at 3, 0.61 at 5, 0.27
  at 7, 0.16 at 9, about 0 from 19. GSM8K is about 0.11 at 3
- **Middle Repeat** (Figure 5): about 0.60 at 3 and 0.10 at 5; at random
  from about 7. BERT falls from about 0.78 to about 0.45
- **Reversed** (Figure 6): about 0.93 at 3, 0.78 at 5, 0.72 at 7, 0.53 at
  9
- **Random order** (Figure 7, 10 seeds): about 0.95 at 3, 0.87 at 5, 0.83
  at 7, 0.65 at 9, 0.49 at 11
- **Parallel** (Figure 8): about 0.94 at 3, 0.82 at 5, 0.53 at 7, 0.30 at
  9. GSM8K about 0.18 at 3
- **Looped Parallel 3X** (Figure 9): about 0.82 at 1, 0.98 at 3, 0.91 at
  5, 0.82 at 7, 0.63 at 9, 0.48 at 11. With one layer affected it is the
  middle layer run three times, and it scores below the full model
- **Iterations** (Figure 10): looping 1 to 28 times for 5 to 31
  parallelized layers. The best count rises roughly linearly with the
  block size, except at 29 and 31. The heatmap peaks at about 0.6 and
  falls with block size whatever the count
- **Ranking** (Figure 11, §3.8): Middle Repeat worst; Skip next; then
  Parallel, Reversed, Random and Looped Parallel 3X. Looped Parallel and
  Random order nearly coincide on Llama2-7B. On BERT, Looped Parallel
  stays between about 0.74 and 0.62 out to 21 layers, against a full
  model of about 0.78
- **Scale** (Figure 12): against the percentage of layers skipped, the
  7B, 13B and 70B curves nearly coincide: about 0.4 at 20%, about 0.1 at
  40%
- **Fine-tuning after skip** (Figure 13, ARC only, one epoch, lr 5e-5,
  batch 64): about 1.4 at 1 skipped layer, against a full-model line that
  was not fine-tuned. Above the frozen skipped model below about 30%
  skipped and below it (under random, at about −0.1) above that
- **Why repeating is worse than skipping** (Figure 15, N = 13): with the
  centre layer repeated, the hidden states drift into a second block of
  the similarity map, and the variance of the last two layers differs
  from Skip's
- **Repeat in place** (Figure 17, A.6): middle layers repeated 2× hold
  about 0.93 to 0.97 from 1 to 27 layers and 0.73 at 29; 3× holds about
  0.80 to 0.87. Both below the full model. GSM8K swings from about 0.3
  to 0.9 at 2×. How the repetition is arranged is not stated
- **Other models** (A.5): Mistral-7B tracks Llama2-7B, with Random order
  best from the plot. Pythia-6.9B is near random for every variant by
  about 10 layers, Middle Repeat and Skip first
- **Frozen BERT** (A.9): the full model scores about 0.593 with a trained
  head only. Differences between variants are a few points on seven
  small tasks, one run each. "Sometimes surpasses the full BERT model
  baseline" refers to single points within that spread

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The first and last few layers are fragile to skipping or swapping; middle layers are not | moderate | Figure 2: single-layer sweeps on Llama2 7B, 13B and 70B, LAMBADA only, one run each. Agrees with [LIT-417](../literature.d/LIT-417.md) on other families |
| C2 | Middle layers share a representation space | weak | Figure 3 similarity maps plus C1. The paper notes high cosine similarity only "may suggest" sharing |
| C3 | At least a few middle layers can be dropped "without catastrophic failure" | moderate as stated, weak as "graceful" | Figure 4. True at 1 to 3 layers; 5 skipped is about 0.6 of the normalized median and GSM8K fails by 3 |
| C4 | Replacing middle layers with copies of the centre layer is the most harmful variant, so the middle layers do different things | moderate | Figures 5, 11, on Llama2-7B and BERT, and the A.5 plots for Mistral and Pythia. Single runs, but the gap is large |
| C5 | Reordering middle layers degrades less than skipping them; random beats reversed | moderate | Figures 6, 7, 11. Random averaged over 10 seeds, reversed and skip single runs |
| C6 | Middle layers can run in parallel, except for math | weak to moderate | Figure 8: about 0.82 median at 5 layers; GSM8K about 0.18 at 3 |
| C7 | Looping the parallel block helps, with the best count proportional to block size | moderate for 3× against 1×, weak for proportionality | Figures 9, 10, 11. One heatmap, Llama2-7B only, exceptions at 29 and 31 |
| C8 | Math and reasoning are more order-dependent than "semantic" tasks | weak | GSM8K and ARC fall fastest across variants on one model; mechanism from one GSM8K transcript (Figure 16) |
| C9 | The skip curve is the same across scale | moderate | Figure 12: Llama2 7B, 13B, 70B, one family, skip only |
| C10 | Frozen models "may gracefully trade accuracy for latency" | unsupported | Abstract, §5. No latency is measured; the one example (Parallel, N = 8, "about half" the latency) is about 0.05 on Figure 8 |
| C11 | Fine-tuning helps after mild skipping and hurts after heavy skipping | weak | Figure 13: ARC only, one run per point, compared with an un-fine-tuned full model. Below 0 on both curves past 30% |
| C12 | Repeating layers internally does not beat the base model | weak | Figure 17, two sentences of text, procedure not described |

## Concepts

- **Normalized benchmark value** — (score − random) / (full model −
  random), per benchmark. 1 is the unmodified model; values can fall
  below 0 or exceed 1
- **Number of affected layers** — the size of the centred middle block
  that an intervention touches, from start layer N to T − N
- **Middle Repeat** — every layer of the block replaced by the centre
  layer (16 in Llama2-7B, 12 in BERT); depth unchanged
- **Parallel Layer** — every layer of the block applied to the same input,
  outputs averaged, the average passed to the remaining layers
- **Looped Parallel** — the parallel block's averaged output fed back
  into the same block a fixed number of times
- **Beginning, middle and ending layers** — blocks of the hidden-state
  cosine-similarity matrix, drawn by eye

## Connections

The single-layer sweep repeats Lad et al. ([LIT-417](../literature.d/LIT-417.md)) on a different
family. [LIT-417](../literature.d/LIT-417.md) is cited as the closest prior work, and this paper calls
its own set a superset. ShortGPT, Shortened LLaMA and STAT, which prune
layers and in some cases retrain, are cited and not in the record.
LayerShuffle, which trains with random layer order, is the training-time
counterpart of the Random variant and is not in the record either.
DenseFormer is cited for cross-layer similarity after depth-weighted
averaging, and is not in the record. The recurrent-depth model of [LIT-683](../literature.d/LIT-683.md) and [SOTA-411](../practices.d/SOTA-411.md) is the
trained counterpart of the looped variants. The weight-sharing ablations
of [LIT-668](../literature.d/LIT-668.md) and [LIT-711](../literature.d/LIT-711.md) are the trained counterpart of Middle Repeat. The
tuned lens ([LIT-569](../literature.d/LIT-569.md)) and logit lens ([LIT-570](../literature.d/LIT-570.md)) read intermediate layers
directly and are not used here.

## Recommendations

- **R1** — When testing whether a frozen model tolerates removing,
  reordering or parallelizing layers, report each benchmark, and include
  a multi-step arithmetic one. A median over tasks hides the first
  failure. *Topic:* analysis-and-evaluation. *Status:* experimental.
  *Strength:* moderate on one model (C3, C6, C8)
- **R2** — If you must cut inference depth of a frozen model without
  retraining, touch only the middle layers. Parallelize or reorder a
  block before deleting it, and do not substitute one layer's weights
  for others'. *Topic:* inference-optimization. *Status:* experimental.
  *Strength:* weak. Frozen, single runs, no latency measured, and the
  usable range is a few layers (C1, C4, C5, C10)
- **R3** — Report depth tolerance as a fraction of depth, not a layer
  count, when comparing model sizes. *Strength:* weak, one family (C9)

## Bearing on the record

**[THEORY-020](../theory.d/THEORY-020.md) is the document this paper bears on most, and it is
evidence.** [THEORY-020](../theory.d/THEORY-020.md) holds, from [LIT-417](../literature.d/LIT-417.md) alone, that middle layers
tolerate deletion and reordering and the first and last do not. This
paper finds the same on Llama2 7B, 13B and 70B, Mistral-7B and BERT,
from a different group: single-layer skips and swaps (Figure 2), and
block reordering beating block deletion (Figure 11). It does not support
one sentence there. [THEORY-020](../theory.d/THEORY-020.md) says "Robustness increases with the number
of layers. Deeper models tolerate more, which rules out the reading that
this is small-model slack." Figure 12 shows Llama2 7B, 13B and 70B
losing performance on the same curve against the fraction of layers
skipped. So a deeper model tolerates more layers removed, and not a
larger share of them. The two readings are compatible only if "more" is
counted in layers. [THEORY-020](../theory.d/THEORY-020.md)'s "whether the shape survives at the
scales the practice registry mostly advises on is untested here" is now
answered for one family at 70B, for skipping only.

[THEORY-020](../theory.d/THEORY-020.md)'s refusal to license pruning is supported, not weakened.
This paper suggests a latency trade, but it measures no latency, and the
one example it computes sits at about 5% of the full model's normalized
median. [THEORY-020](../theory.d/THEORY-020.md)'s "72-95% retention is a large loss" has a parallel
here: 5 skipped layers out of 32 cost about 40% of the normalized median.

**[THEORY-023](../theory.d/THEORY-023.md) is not tested.** The paper partitions layers into three
blocks by cosine similarity, against [LIT-417](../literature.d/LIT-417.md)'s four stages. The two
partitions were drawn on different models by different methods, and
neither is predicted in advance, which is what [THEORY-023](../theory.d/THEORY-023.md)'s
promote_when asks for.

**[SOTA-411](../practices.d/SOTA-411.md) gains outside support for one sentence, from the frozen
side.** It says training at a single depth does not give a model that
improves with more iterations. Here, repeating the middle layers of
frozen Llama2-7B two or three times never beats the unmodified model
(Figure 17), and looping a five-layer parallel block is best at two or three
iterations and falls off after (Figure 10). That is evidence, though
weak: one model, procedure undescribed. It concerns models not trained to
iterate, which is exactly the case that sentence is about.

**[SOTA-403](../practices.d/SOTA-403.md) is not moved.** Middle Repeat, the catastrophic variant, puts
the centre layer's trained weights into other layers' positions at
inference. [SOTA-403](../practices.d/SOTA-403.md) is about weights tied from initialization and
trained that way. A reader could take "sharing weights among middle
layers is catastrophic" (§3.3) as bearing on it. It does not, because
nothing here was trained shared.

**[SOTA-190](../practices.d/SOTA-190.md) and [SOTA-125](../practices.d/SOTA-125.md) are not moved.** They are about how to spend
parameters before training. A frozen model's tolerance of losing two or
three middle layers says nothing about whether training them was worth
it, and the paper makes no such claim.

**[LIT-417](../literature.d/LIT-417.md)'s "more layers means more robustness"** carries the same
ambiguity as [THEORY-020](../theory.d/THEORY-020.md) and the same answer.

No practice in the record covers layer pruning, skipping or reordering
at inference. [THEORY-020](../theory.d/THEORY-020.md) declines one deliberately. This paper does not
supply the missing measurement (quality at a measured latency, against a
pruning method that repairs what it removes).

## Limitations

- No numbers in the text. Every value is a plot reading
- One run per point except random order. No variance anywhere, and the
  benchmark sample sizes are not given
- The headline metric is a median of five normalized benchmarks, which
  hides GSM8K's collapse under every variant
- Llama2-7B carries every intervention. 13B and 70B appear only for
  skipping; Mistral and Pythia get one plot each
- BERT's main results are fine-tuned after the intervention, so they show
  what fine-tuning recovers, not what the frozen model keeps. QQP and
  MNLI were left out
- No latency or throughput is measured. The parallel variant's latency
  saving assumes enough memory to run the block at once
- Figure 13 compares a fine-tuned skipped model with an un-fine-tuned
  full model
- A.3's headline and the sentence above it disagree on whether the
  beginning block grows in proportion to depth
- Figure 17's procedure is not described
- Of this note: plot readings are approximate, and the broken figure
  references were resolved by position

## Open questions

- Does a short fine-tune let a parallelized or looped middle block reach
  the full model at a measured latency saving? §5 proposes it and does
  not run it
- Is the GSM8K collapse arithmetic specifically, as one transcript
  suggests, or any multi-step task?
- Does tolerance as a fraction of depth stay flat beyond Llama2, and
  why is Pythia-6.9B, with parallel attention and MLP, less tolerant?
- Would a model trained with random layer order or parallel blocks keep
  its quality under these interventions? That is the bridge to [SOTA-411](../practices.d/SOTA-411.md)
