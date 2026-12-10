---
status: Proposed
promote_when: >-
  A second group comparing a drafter that fills its block in one pass with
  an autoregressive drafter of the same size, the same conditioning on the
  target and the same training data, under sampling, in a serving engine at
  batch above 1, with more than one run per arm. What would not satisfy it:
  another diffusion drafter reporting a speedup over plain decoding, or over
  third-party EAGLE checkpoints trained on other data, which is a claim
  about that drafter and its training rather than about drafting in one
  pass.
consensus: emerging
consensus_note: >-
  Four groups put a diffusion model in the draft seat and all report a
  speedup over the autoregressive drafter they compared with, but only one
  comparison holds the drafter's size, conditioning and data fixed
  (LIT-tmpeien5, Table 9: one target, one run), and only one holds the
  training data fixed against EAGLE-3 (LIT-tmpeien5, Table 5). The other
  three compare against an untuned same-size drafter or unmatched EAGLE
  heads, at batch 1, mostly greedy. A fifth group's drafter of this kind ran
  slower than plain decoding (LIT-tmpp518a), for reasons of integration
  rather than drafting. Engine support is adoption, not evidence (DP-005).
title: 'Draft the whole block in one pass with a small diffusion drafter conditioned on the target'
version: 1
tags:
- inference-optimization
- generative-modeling
date: '2026-12-09'
source:
# LIT-tmpeien5 (DFlash) holds the only controlled comparison: same size,
# same conditioning, same data, autoregressive against block-parallel.
# LIT-tmpltvjx, LIT-tmpjs8q8 and LIT-tmp3f6sn are the off-the-shelf and
# aligned diffusion-LM drafters, weaker comparisons in the same direction.
# LIT-tmpu956o proves the accept-reject rule survives a multi-step
# diffusion draft.
- LIT-tmpeien5
- LIT-tmpltvjx
- LIT-tmpjs8q8
- LIT-tmp3f6sn
- LIT-tmpu956o
introduced_by:
# Diffusion drafting was first stated by Speculative Diffusion Decoding
# (2024), with an off-the-shelf diffusion LM and no conditioning on the
# target. The small drafter that reads the target's hidden states is
# DFlash's (2026); the instruction here is the combination.
- LIT-tmpltvjx
extends:
- SOTA-227
implementations: []
summary: >-
  An autoregressive drafter pays one serial pass per drafted token, so its
  cost grows with the draft length. A drafter that fills a block of masked
  positions in one forward pass pays once, can draft 10–16 tokens, and is
  verified under [SOTA-227](SOTA-227.md)'s rule unchanged. Conditioned on the target's
  hidden states ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)), it beat an autoregressive drafter of the same
  size, conditioning and data by 1.4× in speedup at lower acceptance, and
  EAGLE-3 trained on the same data by 1.2–1.6×. Single runs, two targets,
  and every comparison is from the method's authors.
---
<!-- inactive-ok-file: SOTA-tmp888ch, SOTA-tmpdco7u, SOTA-tmpg5n20, SOTA-tmph6mmk, SOTA-tmpkb1hi, SOTA-tmpkjk9x, SOTA-tmpnz80k — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# SOTA-tmpo8yhr: Draft the whole block in one pass with a small diffusion drafter conditioned on the target

## What to do

When you control the serving stack and can read the target's hidden states,
replace the autoregressive drafter of [SOTA-227](SOTA-227.md) with a small block-diffusion
model:

1. Give it the target's frozen embedding and output head, and a few
   transformer layers of its own ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) uses five). Sharing the frozen
   embedding and head is untested anywhere in the record ([SOTA-tmpkjk9x](SOTA-tmpkjk9x.md)).
2. Condition every layer on hidden states taken from several of the target's
   layers, injected into its keys and values.
3. At each step, append a block of mask tokens (10–16) after the last
   verified token and fill all of them in **one** denoising pass.
4. Verify the block with the target exactly as [SOTA-227](SOTA-227.md) does, checking each
   drafted token against the probability vector it was actually sampled
   from.

Train it on the target's own regenerated responses, with blocks opened at
sampled anchor positions inside each sequence and every position after the
anchor masked, not a random fraction of them. Sampled anchors beat standard
block masking, τ 4.94 → 5.64 on MATH-500 ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 13, one run),
and in a self-speculative hybrid, masking the whole block beat random
masking by about three points of average score at draft lengths 4 and 8
([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md), Table 5, one pair). DFlash also weights each block
position's cross-entropy by exp(−(k−1)/γ), favouring the early positions
that decide the accepted prefix; its evidence is one pair of training curves
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Figure 5).

The drafter shares the target's output head, so supervising it with the
target's logits rather than its sampled tokens costs little. For
autoregressive drafters, one-hot training on target outputs reached about
48–79% of the logit-distillation gain in block efficiency on two of four
tasks ([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md), Figure 2, read off the plot). No paper tests this for
a block drafter.

## Why

**The drafting cost stops depending on the draft length.** [SOTA-227](SOTA-227.md)'s
walltime formula charges `gamma*c` for drafting because the drafter runs
`gamma` times. A one-pass drafter runs once per block, so the term becomes
`c`, and drafting 16 tokens costs about what drafting one does. That is the
whole mechanism, and the controlled comparison shows it directly. It is not
specific to diffusion: Medusa's heads ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), [SOTA-tmpdco7u](SOTA-tmpdco7u.md)) also draft a block
without a serial pass per token, and no paper here compares a diffusion
drafter with such heads.
[LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)'s Table 9 trains four 5-layer drafters for Qwen3-4B on the same
data at block size 8, and the block-diffusion drafter with key-value
injection accepts **fewer** tokens per cycle than the autoregressive one
(4.2 against 4.8 on GSM8K) and is still faster (3.3× against 2.4×). The same
holds on HumanEval (3.2× against 2.3×) and MT-Bench (2.2× against 1.5×). In
the same table, key-value injection beats feeding the target's features in
at the input under both drafting modes.

**At matched data it beats EAGLE-3, and the margin grows with load.**
[LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)'s Table 5 trains its drafter on exactly EAGLE-3's data for
LLaMA-3.1-8B and serves both in SGLang on one B200. At concurrency 1 it
reaches 2.4×, 2.8× and 2.2× on GSM8K, HumanEval and Alpaca, against 1.9×,
2.0× and 1.8× for EAGLE-3 with a 60-token tree. At concurrency 32 it holds
1.6×, 1.8× and 1.4× while the 60-token tree falls to 0.6×, 0.6× and 0.5×
and the 10-token tree to 1.0×, 1.2× and 0.9×. The paper's headline, 2.5×
over EAGLE-3, is a different comparison: third-party one-layer checkpoints
of unknown training against its own five-layer drafter on 800K samples. The
matched figure is the one to carry.

**The guarantee carries over.** [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md)'s Proposition 2 proves that the
accept-reject rule still returns the target's distribution when the
drafter's probability vector came out of a denoising trajectory nobody can
write down, provided the token is checked against the vector it was drawn
from. It is proved one position at a time; no paper here argues the joint
case for a drafter whose token at one position was drawn knowing tokens to
its right. At temperature 0, where most of the evidence sits, the question
does not arise.

**Off-the-shelf diffusion LMs point the same way, with weaker comparisons.**
[LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md), the first paper to put a diffusion model in the draft seat,
used a 110M masked-diffusion LM with no conditioning on the target and beat
a GPT-2 86M autoregressive drafter by 1.22–1.75× on 1.5B and 2.7B targets at
greedy decoding, but only with an autoregressive warm-up for the first 100
tokens (0.98–1.50× without), and it lost to EAGLE-2 at 33B (2.61× against
3.03×). [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md) used Dream-7B unchanged as the drafter for
Qwen2.5-32B and reached 3.08× against 1.67× for a 7B autoregressive drafter
whose draft length it does not report, greedy, batch 1, one run. [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)
aligned 7B diffusion drafters to 70B targets and beat EAGLE-2 by 4.29×
against 2.94× on Qwen2.5-72B, but with a drafter about seven times the size
of EAGLE-2's, and lost at LLaMA-2-13B (3.22× against 3.48×). None of the
three holds drafter size, data and conditioning fixed, which is why they
corroborate the direction and do not carry the claim. In each the
autoregressive drafter it beat was not aligned to its target, a handicap
DistillSpec ([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md)) puts at 2–24% of wall-clock speedup for a
drafter of fixed size.

## Conditions

**Exactness needs the draft to be a sample.** A drafter that picks its block
by beam search or a separate scorer and then reports a proxy probability
for it, as [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md) does, is exact only at temperature 0. [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)
reports temperature-1 results but never states its acceptance rule or how
the block is sampled, and runs no quality check. Read "lossless" in this
literature as greedy-verified unless a paper says otherwise.

SpecDiff's authors expected an off-the-shelf diffusion drafter to lose
under sampling, because its over-confident marginals put `q(x) > p(x)` more
often ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md), §8 and Appendix E), and that is an argument, not a
measurement. Drafters trained or aligned to the target did not lose much:
DFlash averaged 4.0–4.2× at temperature 1 against 4.9× at 0 ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md),
Table 1), and SpecDiff-2 4.27–4.39× at temperature 1 ([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md), Table
2). The concern binds an unaligned drafter.

**One denoising step, for a drafter trained to draft.** More steps buy
acceptance and lose speed. DiffuSpec's Dream-7B drafter went from 6.99 to
7.33 accepted tokens per round at ten steps and fell from 3.08× to 0.93×,
slower than plain decoding ([LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md), Figure 7a). A drafter distilled
for one step, Uno, gained nothing on its frontier from two or four
([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Appendix G.5), and SpecDiff-2's speedup with an unaligned
drafter fell as steps rose ([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md), Appendix A.2). SpecDiff, with an
untrained drafter, put its best step count at five or fewer ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md)).
Single runs each.

**Batch size halves the gain, and does not reverse it.** [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)'s
Qwen3-8B on MATH-500 in SGLang goes from 5.1× at concurrency 1 to 2.8× at
32. The comparison with EAGLE-3 at matched data (above) is the only one
across load. No diffusion-drafter paper reports a batch size for its
headline table. A drafter trained at block 16 runs at block 8 with little
loss (τ 5.09 against 5.21 for one trained at 8), and the reverse fails
(5.02 against 6.33) ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 8, MATH-500, single runs). So
train at the largest block you might serve and shrink it under load. No
paper here tests a load-dependent block schedule.

**Integration can eat all of it.** [LIT-tmpp518a](../literature.d/LIT-tmpp518a.md) built a block-diffusion
drafter on a parameter-efficient adapter of the target itself and measured
34 tokens/s against 431 for greedy plain decoding, because each verify pass
cost roughly eighteen greedy steps in its integration, with CUDA graphs and
overlap scheduling off. Its authors say this is not evidence against a small
separate drafter, and it is not; it is evidence that the per-pass cost has
to be measured in the engine you serve with, not inferred from acceptance.

**Long contexts need fine-tuning.** Acceptance falls beyond about 4K tokens
of context without it ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 4).

**Do not buy more speed by relaxing acceptance.** [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md) plots
lenient acceptance on DFlash, and the frontier it draws buys little speed
for a large loss of accuracy (read from its Figure 5, one verifier, single
runs; the paper does not draw the conclusion itself). For a drafter trained
on the target, verify exactly.

**It needs the target's hidden states.** Without them the evidence is the
off-the-shelf drafters above, which also need a shared tokenizer and are
weaker comparisons. A self-speculative hybrid that replaces the served model
(TiDAR, [LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md)) is a different trade: it is not lossless against the
model you started with, and it is not covered here. It is filed as [SOTA-tmpkb1hi](SOTA-tmpkb1hi.md), which states the quality it costs and that its speed is measured only at batch 1.

Four narrower practices for diffusion drafters are filed separately: [SOTA-tmpnz80k](SOTA-tmpnz80k.md) (an autoregressive warm-up for an unaligned drafter), [SOTA-tmp888ch](SOTA-tmp888ch.md) (a causal path search at temperature 0 for an off-the-shelf one), [SOTA-tmpg5n20](SOTA-tmpg5n20.md) (aligning a one-pass drafter on the expected accepted streak) and [SOTA-tmph6mmk](SOTA-tmph6mmk.md) (letting the target choose among several sampled drafts).

## Source

Chen et al. (2026), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) — DFlash, the controlled comparison.
Christopher et al. (2024), [LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md); Li et al. (2025), [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md);
Sandler et al. (2025), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md); Zorel et al. (2026), [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md).

## Known implementations

-
