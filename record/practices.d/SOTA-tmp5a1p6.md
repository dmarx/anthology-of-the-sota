---
status: Deferred
promote_when: >-
  A frozen decoder with a block of middle layers run in parallel (looped or
  not), timed at a stated batch size, sequence length, hardware and memory,
  and compared at the same measured latency against deleting a block chosen
  by similarity from the deep half (SOTA-tmpjhp18's rule, without its heal),
  on more than one model, with each benchmark reported separately and more
  than one run where anything is sampled. What would not satisfy it:
  another comparison with skipping a central block at the same number of
  affected layers, which is the source's comparison and is matched neither
  on depth nor on cost, or a latency computed from the layer count.
consensus: unreplicated
consensus_note: >-
  One group (LIT-tmp5deos), one model carrying the result (Llama2-7B), with
  BERT-Large fine-tuned after the intervention, Mistral-7B and Pythia-6.9B
  in one summary plot each, every value read off a plot, one run per point.
  Running a frozen model's layers in parallel to save latency was proposed
  earlier by CQIL (LIT-tmp4ks4c), which the source cites; it is registered
  from its abstract and not read. Nobody has timed it against a deletion of the kind the
  depth-pruning papers recommend.
title: "If a frozen decoder's sequential depth must be cut with no retraining, run a block of its middle layers in parallel and loop that block two or three times, rather than skipping the block"
version: 1
tags:
- inference-optimization
- model-architecture
date: '2026-12-10'
source:
# LIT-tmp5deos (Transformer Layers as Painters) is the only evidence: six
# rewirings of a central block of frozen Llama2-7B, ranked against each
# other, including skip, parallel and looped parallel.
- LIT-tmp5deos
introduced_by:
# The looped-parallel variant is this paper's own. Running a frozen
# model's layers in parallel for latency was proposed earlier by CQIL
# (LIT-tmp4ks4c), cited by LIT-tmp5deos: the older, narrower form, parallel
# without the loop, so it is cited in the body and not named here.
- LIT-tmp5deos
implementations: []
summary: >-
  Sun et al. (2024), [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md): in frozen Llama2-7B, running a central
  block of middle layers in parallel on one input and averaging, and feeding
  that average back through the block three times, degrades a
  chance-normalized median of five benchmarks more slowly than skipping the
  block. Matched on sequential depth rather than on layers affected (the
  record's arithmetic on plot readings), the parallel block is about even
  with skipping and the looped one ahead by up to about 0.2 at deep cuts,
  where all are below half. GSM8K fails under every variant, nothing is
  timed, and the deletion compared is not the one the depth-pruning papers
  recommend.
---
<!-- inactive-ok-file: LIT-tmp4ks4c, SOTA-tmpjhp18 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp5a1p6: If a frozen decoder's sequential depth must be cut with no retraining, run a block of its middle layers in parallel and loop that block two or three times, rather than skipping the block

## What to do

When a trained decoder must run with fewer sequential layer steps, and
nothing about it may be retrained:

1. **Leave the first few and last few layers alone.**
2. **Take a central block of M middle layers and run them in parallel**:
   every layer in the block reads the same input, and their outputs are
   averaged and passed on.
3. **Feed that average back through the same parallel block** two or three
   times before passing it on. Three is the source's default, and the best
   count grows with the block's size.
4. **Count the saving in sequential steps.** A parallel block of M layers
   looped k times saves M − k steps, and costs k·M layer evaluations against
   M, so it needs the memory to run M layers at once and buys latency, not
   compute.
5. **Do not report the result by a median over benchmarks**, and run a
   multi-step arithmetic task: it fails first under every variant
   ([SOTA-tmpzi71g](SOTA-tmpzi71g.md)).

Reordering the middle layers, which the source also finds better than
skipping them, keeps every layer and cuts nothing.

## Why

**Presence matters more than order in the middle of the stack.**
[LIT-tmp5deos](../literature.d/LIT-tmp5deos.md) rewired a centred block of frozen Llama2-7B's 32 layers and
scored ARC, HellaSwag, GSM8K, WinoGrande and LAMBADA, each normalized so
that 0 is chance and 1 the unmodified model, summarized by their median
(every value below is read off its plots, about ±0.03, one run per point).
Skipping the block gives about 0.87 at 3 layers, 0.61 at 5, 0.27 at 7 and
0.16 at 9 (its Figure 4). Running the same block in parallel gives about
0.94, 0.82, 0.53 and 0.30 (Figure 8). Looping the parallel block three times
gives about 0.98 at 3, 0.91 at 5, 0.82 at 7, 0.63 at 9 and 0.48 at 11 (Figure
9), and it is the best of the six variants on Llama2-7B and on BERT-Large
(Figure 11). Shuffling the block is about as good, and copying one layer
into every position is worst.

**Matched on depth, the advantage is smaller and lives in looping.** The
paper compares variants at the same number of affected layers, which is not
the same saving: skipping M layers saves M steps, a parallel block saves M −
1 and a looped one M − 3. Matched on steps saved, from the plot readings
above (the record's arithmetic): skipping 3 layers keeps about 0.87 against
0.82 for a parallel or looped block saving 4; skipping 5 keeps 0.61 against
0.53 for parallel and 0.63 for looped saving 6; skipping 7 keeps 0.27
against 0.30 for parallel and 0.48 for looped saving 8. A single parallel
pass is about even with skipping. Looping is ahead, by about a fifth of the
unmodified model's score at the deepest cut, at three times the block's
compute. Over 1 to 28 iterations, the best count rises roughly in
proportion to the block's size (Figure 10).

## Conditions

**The deletion it beats is the weak one.** The source skips a centred
block. Deleting a block chosen by how little it turns the hidden state,
which lands in the deep half and keeps the last layer, does far better
without any repair: [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) removed 9 of Llama2-7B's 32 layers that
way and MMLU went from 45.39 to 43.96, where a centred skip of 9 is at about
0.16 of the normalized median here. The benchmarks differ, so the two are
not on one scale. No paper compares a parallel block with that deletion,
and until one does this practice cannot say it beats the deletion
[SOTA-tmpjhp18](SOTA-tmpjhp18.md) recommends. That is why it is `Deferred`.

**Nothing is timed.** The paper's one latency example, a parallel block
starting at layer 8 that "should be about half" Llama2-7B's latency, sits
at about 0.05 of the normalized median on its own Figure 8. Running M layers
at once needs their activations in memory together, and whether that is
faster depends on batch size and hardware the paper does not consider.
The earlier proposal, CQIL ([LIT-tmp4ks4c](../literature.d/LIT-tmp4ks4c.md)), ran a pretrained model's middle
layers concurrently on separate GPUs, without the loop, and reports a
measured latency cut of up to 48.3% on LLaMA-33B. That is a timing of the
unlooped form on several devices, and nobody here has read it.

**Reasoning breaks first and stays broken.** GSM8K is about 0.18 with 3
layers in parallel (Figure 8), and falls fastest under every variant. A
model that must do arithmetic is not served by any of these.

**One model, frozen, small cuts.** Llama2-7B carries every number. BERT's
main results are fine-tuned after the intervention. Mistral-7B tracks
Llama2-7B and, from its plot, random order rather than looping is its best
variant; Pythia-6.9B is near chance under every variant by about 10 layers
(Appendix A.5). Looping a single middle layer three times scores about 0.82,
below the unmodified model, so the loop is not free when there is nothing
to parallelize.

**Not about training.** A model trained with parallel or looped blocks is a
different question, and the frozen result says nothing about it.

## Source

Sun, Pickett, Nain and Jones (2024), [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md), read as [NOTE-tmp5n74f](../notes.d/NOTE-tmp5n74f.md).

## Known implementations

-
