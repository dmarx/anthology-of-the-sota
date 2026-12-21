---
number: 582
status: Proposed
formerly:
- SOTA-tmpq0ayw
promote_when: >-
  A second group comparing attention variants of a language model (KV
  sharing across heads or layers, head size, latent or tied projections)
  that sweeps the learning rate for every arm far enough to bracket each
  optimum, at two or more scales, with more than one seed at the points
  that decide the ordering, and reports the ordering at each shared rate
  as well as at each arm's own optimum. What would not satisfy it: a paper
  that tunes every arm and reports only the tuned numbers, which shows the
  protocol was followed and not that it mattered; or a result in another
  domain (batch size, GNNs, embeddings), which belongs to the sibling
  practices named in the body.
consensus: unreplicated
consensus_note: >-
  For language-model attention variants, one group's learning-rate sweeps
  (LIT-880, Figures 4 and 5, one run per point, three arms at each of two
  scales). The general rule, that a baseline compared at someone else's
  hyperparameters is not a baseline, has independent groups behind it in
  other domains (SOTA-218 for batch size, SOTA-346 for diffusion latent
  spaces, SOTA-349 and SOTA-350 for GNNs, SOTA-379 for word embeddings,
  SOTA-453 for knowledge-graph embeddings), which is why this is filed as
  a scope of that rule and not as a novelty. The opposite protocol, fixed
  hyperparameters on purpose, has its own defenders (LIT-711).
title: 'When comparing attention variants of a language model, sweep the learning rate for each arm, because at one shared rate their ordering can reverse'
version: 1
tags:
- analysis-and-evaluation
- training-optimization
- attention-techniques
- model-architecture
date: '2026-12-10'
source:
# LIT-880 (Cross-Layer Attention) tuned three arms at 1B and three at 3B
# and published every point of the sweeps (Appendix A); the reversals
# below are read from those plots. It is the only evidence.
- LIT-880
introduced_by:
# LIT-880 §3.2.2 states it: "The relative performance of different model
# architectures can change depending on the learning rates at which they
# are evaluated." The general rule is older and domain-wide; this is the
# first statement of it for attention variants that the record holds.
- LIT-880
implementations: []
summary: >-
  Brandon et al. (2024), [LIT-880](../literature.d/LIT-880.md). Three attention arms (MQA with 128-wide
  heads, the same with each pair of layers sharing one KV cache, and MQA
  with 64-wide heads) were each swept over learning rate at 1B and 3B. At
  3B the ordering at a shared rate of 6.75 × 10⁻⁴ or below is the reverse
  of the ordering at each arm's own optimum; at 1B the two leading arms
  swap places between 10⁻³ and 1.5 × 10⁻³. The arms' optima differed by up
  to 3.3×. One run per point, read from plots.
---
<!-- pattern-ok-file: retired-citations SOTA-346, SOTA-453, SOTA-462, SOTA-478 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-582: When comparing attention variants of a language model, sweep the learning rate for each arm, because at one shared rate their ordering can reverse

## What to do

When you compare two or more attention designs for a language model
(fewer KV heads, KV shared across layers, a different head size, a latent
or tied projection), sweep the peak learning rate for **each** arm, and
compare the arms at their own optima.

1. Sweep in multiplicative steps ([LIT-880](../literature.d/LIT-880.md) used 1.5×) until perplexity has
   turned up on **both** sides of the best point. An optimum at the edge
   of the sweep is a lower bound, not an optimum.
2. Report the tuned optimum of each arm beside its result, as [LIT-880](../literature.d/LIT-880.md)'s
   Tables 3 and 5 do.
3. If you cannot afford a sweep per arm, say which arm the shared rate
   was tuned for, and treat any gap smaller than the spread the sweep
   shows as unresolved.

## Why

**The arms prefer different learning rates, and the ordering follows.**
[LIT-880](../literature.d/LIT-880.md) tuned three 1B models and three 3B models, all trained from
scratch on the same SlimPajama data, and published every point of both
sweeps (Appendix A, Figures 4 and 5). Its own §3.2.2 gives the reason for
doing so: relative performance "can change depending on the learning
rates at which they are evaluated". Its best rates (Tables 3 and 5):

| arm | best LR, 1B | best LR, 3B |
|---|---|---|
| MQA, 128-wide heads | 1.5 × 10⁻³ | 6.75 × 10⁻⁴ |
| MQA, 128-wide heads, layer pairs share KV | 2.25 × 10⁻³ | 2.25 × 10⁻³ |
| MQA, 64-wide heads | 2.25 × 10⁻³ | 1.0 × 10⁻³ |

**At 3B the ordering reverses.** Tuned, the layer-sharing arm is best
(9.34 validation perplexity), the 64-wide arm second (9.48) and the
128-wide arm last (9.52) (Table 5). Read from Figure 4 (approximate, to
about ±0.01): at a shared 6.75 × 10⁻⁴, the 128-wide arm is best (about
9.52) and the layer-sharing arm last (about 9.59), with the 64-wide arm
between (about 9.57). At a shared 10⁻³ the sharing and 64-wide arms tie
near 9.48 and the 128-wide arm is about 9.54. Three shared rates give
three different orderings.

**At 1B the two leading arms swap.** Tuned, the 128-wide arm is 0.04 ahead
of the layer-sharing arm (12.39 against 12.43, Table 3). Read from Figure
5 (approximate, to about ±0.02): at a shared 10⁻³ the sharing arm is
ahead by about 0.10 (about 12.56 against 12.66), and at 1.5 × 10⁻³ behind
by about 0.13 (12.39 against about 12.52). The 64-wide arm is last at
every rate plotted, so a gap of 0.3 perplexity survived where gaps of 0.1
did not. The 20-model design sweep that the paper draws its other
conclusions from ran at one rate, 3 × 10⁻⁴, that the authors call
"conservative"; there the 1B ordering happens to match the tuned one
(13.54, 13.60, 13.81, Table 1), and every model sits about a perplexity
point above its tuned value. The tuned 128-wide model is 1.15 lower than
its 3 × 10⁻⁴ run.

**A study that does not tune shows what is lost.** [LIT-884](../literature.d/LIT-884.md) compares tied
attention projections, GQA and MQA at 300M and 1.2B with one peak rate,
6 × 10⁻⁵, for every arm. Its note flags this against [LIT-880](../literature.d/LIT-880.md)'s finding,
and most gaps between its arms are 0.03–0.17 perplexity, the size [LIT-880](../literature.d/LIT-880.md)'s 1B sweep shows a shared rate can move. Its
numbers may be right; a reader cannot tell. ([SOTA-478](SOTA-478.md) rests on those
tables and says so.)

## Conditions

- **One group, three arms per scale, one run per point.** The reversals
  are read from two plots. No seeds are reported, so a reversal of 0.03
  may be noise; the 3B reversal (about 0.07 at 6.75 × 10⁻⁴ against 0.18
  tuned, in the opposite direction) is larger than that.
- **The 3B sweep for the layer-sharing arm did not bracket its optimum.**
  Its last point, 2.25 × 10⁻³, is its lowest in Figure 4 (approximate
  reading), against the paper's stated rule of stopping when perplexity
  stops improving. Its tuned 9.34 is therefore an upper bound, and so is
  its lead. The authors call the 3B result unexpected, and a second 3B set
  on another cluster, run at one rate of 10⁻³ carried over from the first
  set's 64-wide optimum, shows the 1B pattern instead (Table 7).
- **Learning rate only.** Warmup, decay, weight decay and initialization
  were shared. Whether they also need retuning per arm is not tested here;
  [SOTA-218](SOTA-218.md) shows that momentum and schedule do when the batch size is the
  variable.
- **Short context, small models.** 1B and 3B, 2K tokens. Nothing says how
  far apart the optima are at 7B and above, or whether µP-style
  parametrization narrows them when the variable is width ([SOTA-143](SOTA-143.md)).
- **Not every comparison needs it.** [LIT-711](../literature.d/LIT-711.md) held every hyperparameter
  fixed across about fifty transformer modifications, on the argument
  that a useful change should not need retuning, and in the one case it
  did tune (25 configurations of the Universal Transformer, 2.40 → 2.265)
  the ordering against the baseline held. A fixed protocol tests
  robustness; it does not measure which design is better at its best.
  Say which question the comparison answers.

## Relation to the record

[SOTA-462](SOTA-462.md), the layer-sharing practice drawn from the same paper, carries
this as one paragraph ("Retune the learning rate"). This document is that
paragraph stated for attention comparisons in general, with the sweep
evidence that the paragraph summarises. The rule is the language-model
case of what [SOTA-218](SOTA-218.md) (batch size), [SOTA-346](SOTA-346.md) (diffusion latent spaces),
[SOTA-349](SOTA-349.md) and [SOTA-350](SOTA-350.md) (graph networks), [SOTA-379](SOTA-379.md) (word embeddings) and
[SOTA-453](SOTA-453.md) (knowledge-graph embeddings) say for their own comparisons.

## Source

Brandon, Mishra et al. (2024), [LIT-880](../literature.d/LIT-880.md) — Reducing Transformer Key-Value
Cache Size with Cross-Layer Attention, §3.2.2, §3.3, Tables 1, 3, 5, 7 and
Appendix A. Read as [NOTE-435](../notes.d/NOTE-435.md).

## Known implementations

-
